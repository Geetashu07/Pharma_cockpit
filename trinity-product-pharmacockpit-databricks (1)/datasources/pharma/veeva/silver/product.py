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

def perform_generic_transformations(df, entity_manager):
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
    entity_id="product",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

if is_incremental:
    target = silver_entity_manager.entity_reader.read()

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

df = df.filter("Country_Code__c IS NOT NULL")

df = perform_generic_transformations(df, silver_entity_manager)
record_type_df = perform_generic_transformations(record_type_df, record_type_silver_entity_manager).selectExpr(
  "id as record_type_id",
  "name as record_type_name"
)
df = df.join(record_type_df, on="record_type_id", how="left")

product_name = df.select("id", "country_code", "name").distinct()

if is_incremental:
  target_product_name = target.select("id", "country_code", "name").distinct()
  product_name = product_name.unionByName(target_product_name).dropDuplicates(["id", "country_code"])

df = df.alias("df").join(
  product_name.alias("pdn"),
  (F.col("df.parent_product_id") == F.col("pdn.id")) & (F.col("df.country_code") == F.col("pdn.country_code")),
  "left"
).selectExpr(
  "df.*",
  "pdn.name as parent_product_name"
)

df = df.withColumn("brand", F.coalesce(F.col("parent_product_name"), F.col("brand")))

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
