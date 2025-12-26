# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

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
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "refresh_mode", RefreshMode.INCREMENTAL.value, RefreshMode.values()
)

# COMMAND ----------

refresh_mode = dbutils.widgets.get("refresh_mode")

refresh_mode = RefreshMode(refresh_mode)
is_incremental = refresh_mode == RefreshMode.INCREMENTAL
entity_id = "dim_cycleplan_target_frequency"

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

target_entity_id = notebook_name
silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_PH,
    entity_id=target_entity_id,
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)
cycle_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_newspage_ph_bronze", "rb01_cycleplan"
)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = df.selectExpr(
    "CompanyCode",
    "PartnerCode",
    "PartnerName",
    "CyclePlanCd",
    "AssType",
    "AssCd",
    "Txt1",
    "Txt2",
    "Txt3",
    "Txt4",
    "Txt5",
    "Decimal1",
    "Decimal2",
    "Decimal3",
    "Decimal4",
    "Decimal5",
    "tenant_id",
    "month_id",
    "date_id",
    "_rescued_data",
    "trinity_created_at",
    "trinity_updated_at",
    "trinity_raw_file_path",
    "trinity_raw_file_name",
    """stack(6,
        'F2FVisitTarget', F2FVisitTarget,
        'MercTarget', MercTarget,
        'SurveyTarget', SurveyTarget,
        'OrderAfterF2FTarget', OrderAfterF2FTarget,
        'RemoteCallTarget', RemoteCallTarget,
        'DetailingTarget', DetailingTarget
    ) as (TargetType, TargetValue)""",
).filter("TargetValue IS NOT NULL")

# COMMAND ----------

df = (
    df.join(
        cycle_df,
        on=F.concat_ws("_", F.lit("Newspage_PH"), df["CompanyCode"], df["CyclePlanCd"])
        == F.concat(cycle_df["CompanyCode"], F.lit("_"), cycle_df["CyclePlanCd"]),
        how="left",
    )
    .select(df["*"], cycle_df["RouteType"])
    .withColumn(
        "SalesTeamName",
        F.when(F.col("RouteType") == "O", "Sales Team")
        .when(F.col("RouteType") == "T", "Telesales Team")
        .when(F.col("RouteType") == "M", "Detailing Team"),
    )
    .drop("RouteType")
)

# COMMAND ----------

df = silver_entity_manager.entity_transformer.rename_columns(df)
df = silver_entity_manager.entity_transformer.derive_columns(df)
# df = silver_entity_manager.entity_transformer.dedup(df)

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.select_columns(df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.cast_datatype(final_df)
# final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
