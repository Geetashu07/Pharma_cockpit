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
# MAGIC # Functions

# COMMAND ----------

def basic_transformations(df, entity_manager):
    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.rename_columns(df)
    df = entity_manager.entity_transformer.cast_datatype(df)
    df = entity_manager.entity_transformer.dedup(df)
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="sales_order",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

user_territory_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="user_territory_history",
    layer_id=Layer.SILVER,
)

user_territory_df = user_territory_silver_entity_manager.entity_reader.read()

record_type_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="record_type",
    layer_id=Layer.SILVER,
)

record_type_df = record_type_silver_entity_manager.entity_reader.read_source(incremental=False)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = basic_transformations(df, silver_entity_manager)
record_type_df = basic_transformations(record_type_df, record_type_silver_entity_manager)

df = (
    df.alias("df")
    .join(
        record_type_df.selectExpr("id as record_type_id", "name AS order_type").alias("record_type_df"),
        F.col("df.record_type_id") == F.col("record_type_df.record_type_id"),
        how="left"
    )
    .join(
        user_territory_df.selectExpr("territory_id", "user_id as owner_id", "start_date", "end_date").alias("user_territory_df"),
        (
            (F.col("df.owner_id") == F.col("user_territory_df.owner_id")) &
            (F.col("df.order_date").between(F.col("user_territory_df.start_date"), F.col("user_territory_df.end_date")))
        ),
        how="left"
    )
    .selectExpr(
        "df.*",
        "record_type_df.order_type",
        "user_territory_df.territory_id"
    )
)

window_spec = W.partitionBy("id", "owner_id").orderBy(F.col("territory_id").desc())
df = df.withColumn("row_num", F.row_number().over(window_spec)).filter("row_num = 1").drop("row_num")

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
