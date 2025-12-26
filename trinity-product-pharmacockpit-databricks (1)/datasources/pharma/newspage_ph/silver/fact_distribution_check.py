# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os

from pyspark.sql import functions as F

from pharma import (
    Datasource,
    DataSubDomain,
    Layer,
    ReadStrategy,
    RefreshMode,
    WriteStrategyMode,
)
from pharma.env import CatalogManager
from pharma.config.lakehouse import LakehouseConfig
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

datasource_config = LakehouseConfig(
    id=Datasource.NEWSPAGE_PH,
    data_sub_domain=DataSubDomain.PHARMA,
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "refresh_mode", RefreshMode.INCREMENTAL.value, RefreshMode.values()
)
refresh_mode = dbutils.widgets.get("refresh_mode")

# COMMAND ----------

entity_id = "fact_distribution_check"
refresh_mode = RefreshMode(refresh_mode)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def get_select_expr(dtl_df, hdr_df, join_key) -> str:
    excluded_cols = [
        "_rescued_data",
        "date_id",
        "month_id",
        "tenant_id",
        "trinity_created_at",
        "trinity_raw_file_name",
        "trinity_raw_file_path",
        "trinity_updated_at",
    ]
    excluded_cols += join_key
    common_cols = [
        col.lower()
        for col in dtl_df.columns
        if col.lower() in [c.lower() for c in hdr_df.columns]
        and col.lower() not in [e.lower() for e in excluded_cols]
    ]
    select_expr = []

    for col in dtl_df.columns:
        if col.lower() in common_cols:
            select_expr.append(F.col(f"dtl.{col}").alias(f"dtl_{col}"))
        else:
            select_expr.append(F.col(f"dtl.{col}"))

    for col in hdr_df.columns:
        if col.lower() in common_cols:
            select_expr.append(F.col(f"hdr.{col}").alias(f"hdr_{col}"))
        elif col.lower() not in [
            e.lower() for e in excluded_cols
        ] and col.lower() not in [jk.lower() for jk in join_key]:
            select_expr.append(F.col(f"hdr.{col}"))

    return select_expr

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

notebook_name = os.path.basename(
    dbutils.notebook.entry_point.getDbutils()
    .notebook()
    .getContext()
    .notebookPath()
    .get()
)
logger = Logger(notebook_name)

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_PH,
    entity_id=entity_id,
    layer_id=Layer.SILVER,
)

qualified_target_table_name = silver_entity_manager.qualified_table_name
write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None
is_incremental = refresh_mode == RefreshMode.INCREMENTAL

# COMMAND ----------

logger.info(f"Running load for {qualified_target_table_name}")

if is_incremental:
    logger.info(f"Running in incremental refresh mode")
else:
    logger.info(f"Running in full refresh mode")

# COMMAND ----------

# MAGIC %md
# MAGIC # Read source data

# COMMAND ----------

# Get the source data - will use autoloader based on config
df = silver_entity_manager.entity_reader.read_source(
    incremental=is_incremental,
    incremental_start_time=None,
    incremental_end_time=None,
)
rb02_merchhdr_dc_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_newspage_ph_bronze", "rb02_merchhdr_dc"
)

# COMMAND ----------

if not df:
    dbutils.notebook.exit(
        f"DATA_NOT_FOUND: No data was found on raw layer for {entity_id}"
    )

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

join_key = ["CompanyCode", "TxnKey"]
select_expr = get_select_expr(df, rb02_merchhdr_dc_df, join_key)
print(df.count())
df = df.alias("dtl").join(rb02_merchhdr_dc_df.alias("hdr"), on=join_key, how="inner")
print(df.count())
df = df.select(*select_expr)

# COMMAND ----------

# df = df.join(rb02_merchhdr_dc_df, on=["CompanyCode", "TxnKey"], how="inner").select(
#     df["*"],
#     rb02_merchhdr_dc_df["NodeID"],
#     rb02_merchhdr_dc_df["PartnerCode"],
#     rb02_merchhdr_dc_df["PartnerName"],
#     rb02_merchhdr_dc_df["SalesRepCode"],
#     rb02_merchhdr_dc_df["SalesRepName"],
#     rb02_merchhdr_dc_df["POSCode"],
#     rb02_merchhdr_dc_df["POSName"],
#     rb02_merchhdr_dc_df["Rexcode"],
#     rb02_merchhdr_dc_df["TrxNo"],
#     rb02_merchhdr_dc_df["TrxStatus"],
#     rb02_merchhdr_dc_df["TrxDate"],
#     rb02_merchhdr_dc_df["TrxTimestamp"],
#     rb02_merchhdr_dc_df["UserID"],
#     rb02_merchhdr_dc_df["VisitKey"],
#     rb02_merchhdr_dc_df["VisitCycleCode"],
#     rb02_merchhdr_dc_df["TimeIn"],
#     rb02_merchhdr_dc_df["TimeOut"],
#     rb02_merchhdr_dc_df["TreeID"],
# )

# COMMAND ----------

# Rename columns
df = silver_entity_manager.entity_transformer.rename_columns(df)

# De duping
df = silver_entity_manager.entity_transformer.dedup(df)

# Add audit columns
df = silver_entity_manager.entity_transformer.add_audit_columns(df)

# Cast datatypes
df = silver_entity_manager.entity_transformer.cast_datatype(df)

# Select only configured columns
df = silver_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Load

# COMMAND ----------

silver_entity_manager.entity_writer.write(df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
