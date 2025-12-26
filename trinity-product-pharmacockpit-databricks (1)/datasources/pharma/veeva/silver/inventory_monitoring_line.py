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

def perform_basic_transformations(df, entity_manager):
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
    entity_id="inventory_monitoring_line",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

inventorymonitoring_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="inventorymonitoring",
    layer_id=Layer.SILVER,
)
inventorymonitoring_df = inventorymonitoring_silver_entity_manager.entity_reader.read_source(incremental=False)

assortment_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="assortment",
    layer_id=Layer.SILVER,
)
assortment_df = assortment_silver_entity_manager.entity_reader.read_source(incremental=False)

assortmentline_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="assortmentline",
    layer_id=Layer.SILVER,
)
assortmentline_df = assortmentline_silver_entity_manager.entity_reader.read_source(incremental=False)

userterritoryhistory_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="user_territory_history",
    layer_id=Layer.SILVER,
)
userterritoryhistory_df = userterritoryhistory_silver_entity_manager.entity_reader.read()

call_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="call",
    layer_id=Layer.SILVER,
)
call_df = call_silver_entity_manager.entity_reader.read()

product_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="product",
    layer_id=Layer.SILVER,
)
product_df = product_silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = perform_basic_transformations(df, silver_entity_manager)
inventorymonitoring_df = perform_basic_transformations(inventorymonitoring_df, inventorymonitoring_silver_entity_manager)
assortment_df = perform_basic_transformations(assortment_df, assortment_silver_entity_manager)
assortmentline_df = perform_basic_transformations(assortmentline_df, assortmentline_silver_entity_manager)

# COMMAND ----------

df = df.selectExpr(
    "inventory_monitoring_id","product_id", "created_by_id", "is_audited",
    "in_stock", "facings_simple", "last_modified_date", "last_modified_by_id",
    "system_mod_stamp", "is_deleted", "tenant_id", "month_id", "date_id",
    "trinity_created_at", "trinity_updated_at", "trinity_raw_file_name"
)

inventorymonitoring_df = inventorymonitoring_df.selectExpr(
    "id as inventory_monitoring_id", "assortment_id", "call_id", "account_id",
    "inventory_monitoring_date", "created_date"
)

assortment_df = assortment_df.selectExpr(
    "id as assortment_id", "external_id", "country_code"
)

call_df = call_df.selectExpr(
    "id as call_id", "sales_territory_id"
).distinct()

userterritoryhistory_df = userterritoryhistory_df.selectExpr(
    "user_id", "territory_id as sales_territory_id", "start_date", "end_date"
)

product_df = product_df.selectExpr(
    "id as product_id", "name as product_display_name"
)

assortmentline_df = assortmentline_df.select("assortment_id", "product_id").distinct()

joined_df = (inventorymonitoring_df
    .join(
        assortment_df.alias("assortment_df"),
        on=["assortment_id"],
        how="left"
    )
    .join(
        call_df.filter(F.col("is_parent_call")).alias("call_df"),
        on=["call_id"],
        how="left"
    )
    .join(
        assortmentline_df.alias("assortmentline_df"),
        on=["assortment_id"],
        how="left"
    )
)

final_df = (df.alias("df")
    .join(
        joined_df.alias("joined_df"),
        on=["inventory_monitoring_id"],
        how="left"
    )
    .join(
        userterritoryhistory_df.alias("userterritoryhistory_df"),
        (F.col("df.created_by_id") == F.col("userterritoryhistory_df.user_id")) &
        (F.col("joined_df.inventory_monitoring_date") >= F.col("userterritoryhistory_df.start_date")) &
        (F.col("joined_df.inventory_monitoring_date") <= F.col("userterritoryhistory_df.end_date")),
        "left"
    )
    .join(
        product_df.alias("product_df"),
        on=["product_id"],
        how="left"
    )
    .selectExpr(
        # "df.distribution_audit_id",
        "df.inventory_monitoring_id as inventory_monitoring_id",
        "joined_df.assortment_id",
        "joined_df.call_id",
        "joined_df.account_id",
        "COALESCE(df.product_id, joined_df.product_id) AS product_id",
        "df.created_by_id",
        "joined_df.external_id",
        "COALESCE(joined_df.sales_territory_id, userterritoryhistory_df.sales_territory_id) AS sales_territory_id",
        "df.is_audited",
        """CASE WHEN joined_df.external_id LIKE '%OM%' AND joined_df.external_id LIKE '%IM%' THEN -1 
         WHEN joined_df.external_id LIKE '%OM%' THEN 0 
         WHEN joined_df.external_id LIKE '%IM%' AND product_df.product_display_name not like '%ES MSL%' THEN 1
         WHEN joined_df.external_id IS NULL THEN NULL
         ELSE -1 END AS is_msl""",
        "df.in_stock",
        """IF(joined_df.external_id LIKE '%IM%' AND product_df.product_display_name not like '%ES MSL%' AND df.in_stock = 1, 1, 0) AS msl_in_stock""",
        "joined_df.country_code",
        "df.facings_simple",
        "joined_df.inventory_monitoring_date",
        "df.last_modified_date",
        "df.last_modified_by_id",
        "joined_df.created_date",
        "df.system_mod_stamp",
        "df.is_deleted",
        "df.tenant_id",
        "df.month_id",
        "df.date_id",
        "df.trinity_created_at",
        "df.trinity_updated_at",
        "df.trinity_raw_file_name"
    ).filter("country_code is not null")
)

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.select_columns(final_df)
final_df = silver_entity_manager.entity_transformer.dedup(final_df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.cast_datatype(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
