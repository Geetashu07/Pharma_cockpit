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
# MAGIC # Functions

# COMMAND ----------

def basic_transformations(df, entity_manager):
    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.rename_columns(df)
    df = entity_manager.entity_transformer.dedup(df)
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="event",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

country_temp_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="country_temp",
    layer_id=Layer.SILVER,
)

country_temp_df = country_temp_silver_entity_manager.entity_reader.read_source(incremental=False)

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

# COMMAND ----------

df = basic_transformations(df, silver_entity_manager)
country_temp_df = basic_transformations(country_temp_df, country_temp_silver_entity_manager)
record_type_df = basic_transformations(record_type_df, record_type_silver_entity_manager)

df = (
    df.alias("df")
    .join(
        record_type_df.selectExpr("id as record_type_id", "name AS record_type"),
        on=["record_type_id"],
        how="left"
    )
    .join(
        country_temp_df.selectExpr("id as country_id", "country"),
        on=["country_id"],
        how="left"
    )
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
