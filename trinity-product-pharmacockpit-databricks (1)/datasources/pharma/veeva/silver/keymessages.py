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

active_countries = [
    'US',
    'ES',
    'PT'
]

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
    df = entity_manager.entity_transformer.rename_columns(df)
    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.dedup(df)
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="key_messages",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

key_message_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="key_message",
    layer_id=Layer.SILVER,
)

key_message_df = key_message_silver_entity_manager.entity_reader.read_source(incremental=False)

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

df = basic_transformations(df, silver_entity_manager)
key_message_df = basic_transformations(key_message_df, key_message_silver_entity_manager)
call_df = call_df.selectExpr("id as call_id", "country_code")

if is_incremental:
    min_date_id = int(df.select(F.min("date_id")).collect()[0][0])
    key_message_df = key_message_df.filter(F.col("date_id") >= min_date_id)

df = (
    df.alias("df")
    .join(
        key_message_df.selectExpr("id as key_message_id", "name as key_message").alias("key_message_df"),
        on=["key_message_id"],
        how="left"
    ).join(
        call_df.select("call_id", "country_code"),
        on=["call_id"],
        how="left"
    ).filter(F.col("country_code").isin(active_countries))
)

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
