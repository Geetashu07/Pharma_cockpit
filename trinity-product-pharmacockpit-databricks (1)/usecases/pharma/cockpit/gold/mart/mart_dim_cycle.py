# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pyspark.sql import functions as F
from pyspark.sql.connect.dataframe import DataFrame
from pyspark.sql.window import Window as W

from pharma import (
    CountryCode,
    Datasource,
    Usecase,
    DataSubDomain,
    Layer,
    ReadStrategy,
    RefreshMode,
    WriteStrategyMode,
)
from pharma.config.lakehouse import LakehouseConfig
from pharma.env.env import SQLServerManager
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

# dbutils.widgets.dropdown(
#     "refresh_mode", RefreshMode.INCREMENTAL.value, RefreshMode.values()
# )
dbutils.widgets.dropdown(
    "datasource", Datasource.NEWSPAGE_PH.value, Datasource.values()
)
dbutils.widgets.multiselect(
    "country_code", CountryCode.GREAT_BRITAIN.value, ["ALL", *CountryCode.values()]
)

# COMMAND ----------

datasource = Datasource(dbutils.widgets.get("datasource"))
country_codes = dbutils.widgets.get("country_code").split(",")

if "ALL" in country_codes or country_codes == "":
    country_codes = CountryCode.values()

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def merge_app_cycles(df: DataFrame) -> DataFrame:
    """
    Merge cycles related data added via App to the DataFrame.

    Args:
        df (DataFrame): The input DataFrame.

    Returns:
        DataFrame: The DataFrame with cycles data from App merged.
    """

    # Get distinct sources and countries from the DataFrame
    sources = [row["source"] for row in df.select("source").distinct().collect()]
    countries = [row["country"] for row in df.select("country").distinct().collect()]

    if not sources:
        logger.warning(f"No sources found in DataFrame for entity {target_entity_id}")
        return df

    # format the sources and countries for usability in expressions
    sources_formatted = "(" + ", ".join(f"'{s}'" for s in sources) + ")"
    countries_formatted = "(" + ", ".join(f"'{c}'" for c in countries) + ")"

    query = (
        "SELECT * "
        "FROM dbo.cycle_new "
        f"WHERE source IN {sources_formatted} and Country in {countries_formatted}"
    )

    app_cycles = SQLServerManager.lov.read(query=query)

    app_cycles = app_cycles.withColumns(
        {
            "EditedByApp": F.lit(True),
            "CycleDescription": F.col("CycleName"),
            "Channel_LOV": F.col("Channel"),
            "Status_LOV": F.when(F.col("isActive") == 1, F.lit("Active")).otherwise(
                F.lit("Inactive")
            ),
            "IsDeleted": F.lit(False),
        }
    )

    # Find columns present in both DataFrame and mappings
    common_columns = set(list(df.columns)).intersection(set(app_cycles.columns))

    app_cycles = app_cycles.select(*common_columns)

    if not app_cycles.take(1):
        logger.warning(
            f"No cycles found for entity {target_entity_id}, sources {sources} and countries {countries}"
        )
        return df

    # It is possible that some cycles already exist in df and there are some cycles coming only from app
    # If app cycle exists already in df, update the common columns

    select_exprs = [
        f"df.{col} AS {col}"
        for col in df.columns
        if col not in common_columns or col == "CycleId"
    ] + [
        f"coalesce(app_cycles.{col}, df.{col}) AS {col}"
        for col in common_columns
        if col != "CycleId"
    ]

    df = (
        df.alias("df")
        .join(app_cycles.alias("app_cycles"), on=["CycleId"], how="left")
        .selectExpr(*select_exprs)
    )

    # Get new app cycles from app and union them with df
    new_app_cycle = app_cycles.join(df, on=["CycleId"], how="left_anti")

    df = df.unionByName(new_app_cycle, allowMissingColumns=True)

    return df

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

write_mode = WriteStrategyMode.REPLACE_WHERE
replace_condition = (
    f"Source = '{datasource.gold_value}' and Country in ({str(country_codes)[1:-1]})"
)

country_filter_expression = (
    F.col("country_code").isin(country_codes) if country_codes else F.lit(True)
)

target_entity_id = notebook_name
target_entity_manager = EntityManager(
    lakehouse_id=Usecase.COCKPIT,
    entity_id=target_entity_id,
    layer_id=Layer.GOLD,
)
target_rows = target_entity_manager.entity_reader.read()

if not target_rows:
    write_mode = WriteStrategyMode.OVERWRITE

# Mapping of datasource main entity
match datasource:
    case Datasource.NEWSPAGE_PH:
        source_entity_id = "dim_cycleplan"
    case Datasource.CEGEDIM:
        source_entity_id = "dim_period"
    case Datasource.UNIVERSAL:
        source_entity_id = "dim_cycle"
    case Datasource.VEEVA:
        source_entity_id = "cycle"
    case _:
        dbutils.notebook.exit(
            f"Cannot build entity for {datasource.name} as there is no corresponding entity in silver layer"
        )

source_entity_manager = EntityManager(
    lakehouse_id=datasource,
    entity_id=source_entity_id,
    layer_id=Layer.SILVER,
)

source_df = source_entity_manager.entity_reader.read(
    filter_expression=country_filter_expression
)

if source_df.isEmpty():
    dbutils.notebook.exit("No new records")

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# DBTITLE 1,Newspage_PH transformations
if datasource == Datasource.NEWSPAGE_PH:
    df = source_df.withColumnsRenamed(
        {
            "cycle_plan_cd": "CycleSrcId",
            "route_type": "RouteType",
            "cycle_plan_desc": "CycleDescription",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "country_code": "Country",
        }
    )

# COMMAND ----------

# DBTITLE 1,Cegedim Transformations
if datasource == Datasource.CEGEDIM:
    df = source_df.withColumnsRenamed(
        {
            "period_id": "CycleSrcId",
            "description": "CycleDescription",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "status": "Status_LOV",
            "country_code": "Country",
        }
    )
    df = df.withColumns(
        {
            "Channel_LOV": F.coalesce(F.col("team_name"), F.lit("Unknown")),
        }
    )

# COMMAND ----------

# DBTITLE 1,Universal Transformations
if datasource == Datasource.UNIVERSAL:
    df = source_df.withColumnsRenamed(
        {
            "cycle_src_id": "CycleSrcId",
            "cycle_description": "CycleDescription",
            "cycle_name": "CycleName",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "external_id": "ExternalId",
            "is_deleted": "IsDeleted",
            "country_code": "Country",
            "status": "Status_LOV",
            "channel": "Channel_LOV",
        }
    )

# COMMAND ----------

# DBTITLE 1,Veeva Transformations
if datasource == Datasource.VEEVA:
    df = source_df.withColumnsRenamed(
        {
            "id": "CycleSrcId",
            "external_id": "ExternalId",
            "over_reached_threshold": "OverReachedThreshold",
            "under_reached_threshold": "UnderReachedThreshold",
            "is_deleted": "IsDeleted",
            "description": "CycleDescription",
            "name": "CycleName",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "line_of_business": "Channel_LOV",
            "status": "Status_LOV",
            "country_code": "Country",
        }
    )

# COMMAND ----------

# DBTITLE 1,Common Transformations
df = df.withColumn("Source", F.lit(datasource.gold_value))

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.rename_columns(df)
df = target_entity_manager.entity_transformer.derive_columns(df)
df = target_entity_manager.entity_transformer.add_missing_columns(df)

# COMMAND ----------

# DBTITLE 1,Merge cycles from Power App
df = merge_app_cycles(df)

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.apply_defaults(df)

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

# DBTITLE 1,Add Audit Columns & Rearrange Columns
df = target_entity_manager.entity_transformer.add_partition_code(df)
df = target_entity_manager.entity_transformer.cast_datatype(df)
df = target_entity_manager.entity_transformer.add_audit_columns(df)
df = target_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

target_entity_manager.entity_writer.write(
    df, mode=write_mode, replace_condition=replace_condition
)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
