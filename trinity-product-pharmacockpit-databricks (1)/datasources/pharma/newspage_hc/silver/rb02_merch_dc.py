# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pyspark.sql import functions as F
from pyspark.sql.window import Window as W

from pharma import (
    Datasource,
    DataSubDomain,
    Layer,
    ReadStrategy,
    RefreshMode,
    WriteStrategyMode,
)
from pharma.config.lakehouse import LakehouseConfig
from pharma.env.env import Catalog, CatalogManager
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "refresh_mode", RefreshMode.INCREMENTAL.value, RefreshMode.values()
)

# COMMAND ----------

refresh_mode = dbutils.widgets.get("refresh_mode")

refresh_mode = RefreshMode(refresh_mode)
is_incremental = refresh_mode == RefreshMode.INCREMENTAL

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_HC,
    entity_id="rb02_merch_dc",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

hdr_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_HC,
    entity_id="rb02_merchhdr_dc",
    layer_id=Layer.BRONZE,
)

hdr_df = hdr_entity_manager.entity_reader.read()

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

hdr_df = hdr_df.alias("hdr_df").join(
    df.agg(F.min("date_id").alias("date_id")).alias("df"),
    F.col("hdr_df.date_id") >= F.col("df.date_id"),
    "left_semi"
)

hdr_df = hdr_df.select(
    "CompanyCode",
    "PartnerCode",
    "PartnerName",
    "SalesRepCode",
    "SalesRepName",
    "POSCode",
    "POSName",
    "UserID",
    "TreeID",
    "NodeID",
    "TxnKey",
    "TrxNo",
    "TrxStatus",
    "TrxDate",
    "TrxTimestamp",
    "Rexcode",
    "VisitKey",
    "VisitCycleCode",
    "TimeIn",
    "TimeOut"
).filter("LEFT(TxnKey, 8) = 'DCPHAPHA'").dropDuplicates(["TxnKey", "CompanyCode"])

df = df.join(hdr_df,
             on=["TxnKey", "CompanyCode"],
             how="inner")

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.derive_columns(df)
final_df = silver_entity_manager.entity_transformer.rename_columns(final_df)
final_df = silver_entity_manager.entity_transformer.cast_datatype(final_df)
final_df = silver_entity_manager.entity_transformer.trim(final_df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)
final_df = silver_entity_manager.entity_transformer.select_columns(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
