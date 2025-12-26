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
    lakehouse_id=Datasource.VEEVA,
    entity_id="call",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

user_territory_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="user_territory_history",
    layer_id=Layer.SILVER,
)
user_territory_df = user_territory_silver_entity_manager.entity_reader.read()

sales_territory_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="sales_territory_history",
    layer_id=Layer.SILVER,
)
sales_territory_df = sales_territory_silver_entity_manager.entity_reader.read()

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

df = silver_entity_manager.entity_transformer.derive_columns(df)    
df = silver_entity_manager.entity_transformer.rename_columns(df)
df = silver_entity_manager.entity_transformer.dedup(df)

# COMMAND ----------

min_date_id = df.select(F.min("date_id")).collect()[0][0]

record_type_df = record_type_silver_entity_manager.entity_transformer.dedup(record_type_df)
record_type_df = record_type_df.filter(F.col("date_id") >= min_date_id).selectExpr(
    "Id as record_type_id", "name as detailing_type", "name as event_type", "date_id"
)

user_territory_df = user_territory_df.filter((F.col("date_id") >= min_date_id) & (F.col("is_latest"))).selectExpr(
    "user_id", "territory_id as sales_territory_id", "id as user_territory_id", "start_date", "end_date"
)
territory_df = (
    df.select("id", "owner_id", "call_date").alias("df")
    .join(
        user_territory_df.alias("user_territory_df"),
        (F.col("df.owner_id") == F.col("user_territory_df.user_id"))
        & (F.col("df.call_date").between(F.col("user_territory_df.start_date"), F.col("user_territory_df.end_date"))),
        "left"
    ).select("id", "sales_territory_id", "user_territory_id")
)
territory_df = territory_df.join(
    territory_df.groupBy("id").agg(F.count(F.col("id")).alias("id_count")).filter("id_count=1"),
    on=["id"],
    how="left_semi"
)

window_spec = W.partitionBy("name", "country_code").orderBy(F.col("end_date").desc())

sales_territory_df = sales_territory_df.withColumn(
    "row_num", F.row_number().over(window_spec)
).filter("row_num=1").selectExpr("id as sales_territory_id", "name as territory", "country_code")

# to select
df = df.filter("country_code is not null").alias("df").join(
    record_type_df.alias("record_type_df"), on=["record_type_id"], how="left",
).join(
    territory_df.alias("territory_df"), on=["id"], how="left",
).join(
    sales_territory_df.alias("sales_territory_df"), on=["territory", "country_code"], how="left"
).selectExpr(
    "df.*",
    "record_type_df.event_type",
    "record_type_df.detailing_type",
    """COALESCE(
        territory_df.sales_territory_id ,
        sales_territory_df.sales_territory_id
        ) AS sales_territory_id""",
    "territory_df.user_territory_id"
)

# df = df.filter(F.col("is_parent_call"))

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.select_columns(df)
final_df = silver_entity_manager.entity_transformer.cast_datatype(final_df)
final_df = silver_entity_manager.entity_transformer.select_columns(final_df)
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
