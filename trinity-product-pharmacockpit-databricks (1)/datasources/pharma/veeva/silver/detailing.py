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
# MAGIC # Constants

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
    lakehouse_id=Datasource.VEEVA,
    entity_id="detailing",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

call_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="call",
    layer_id=Layer.SILVER,
)
call_df = call_silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = silver_entity_manager.entity_transformer.derive_columns(df)
df = silver_entity_manager.entity_transformer.rename_columns(df)
df = silver_entity_manager.entity_transformer.dedup(df)

# COMMAND ----------

call_df = call_df.selectExpr("id", "owner_id", "sales_territory_id", "country_code").distinct()
df = (
    df.alias("df").join(
        call_df.alias("call_df"),
        on=F.col("df.call_2_id") == F.col("call_df.id"),
        how="left"
    ).selectExpr(
        "df.*",
        "call_df.owner_id", # sales_rep_id
        "call_df.sales_territory_id",
        "call_df.country_code"
    )
)
df = df.withColumn("is_parent_call", F.lit(1)) # needs clarification

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.select_columns(df)
final_df = silver_entity_manager.entity_transformer.cast_datatype(final_df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
