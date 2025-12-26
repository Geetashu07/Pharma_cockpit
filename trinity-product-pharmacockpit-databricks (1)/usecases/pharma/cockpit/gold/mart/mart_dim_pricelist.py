# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pyspark.sql import functions as F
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
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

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
        source_entity_id = "dim_pricelist"
    case Datasource.CEGEDIM:
        source_entity_id = ""
    case Datasource.UNIVERSAL:
        source_entity_id = ""
    case Datasource.VEEVA:
        source_entity_id = ""
    case _:
        dbutils.notebook.exit(
            f"Cannot build entity for {datasource.name} as there is no corresponding entity in silver layer"
        )

source_entity_manager = EntityManager(
    lakehouse_id=datasource,
    entity_id=source_entity_id,
    layer_id=Layer.SILVER,
)

source_df = source_entity_manager.entity_reader.read()

logger.info(f"Applying filter expression {country_filter_expression}")
source_df = source_df.filter(country_filter_expression)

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
            "price_list_code": "PriceListSrcId",
            "price_list_desc": "PriceListDesc",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "imported_from_sap": "ImportedFromSAP",
            "is_return_price_list": "IsReturnPriceList",
            "return_threshold_perc": "ReturnThresholdPerc",
            "threshold_validation_type": "ThresholdValidationType",
            "discount_perc": "DiscountPerc",
            "country_code": "Country",
        }
    )
    df = df.withColumns(
        {
            "ImportedFromSAP": F.when(F.col("ImportedFromSAP"), 1).otherwise(0),
            "IsReturnPriceList": F.when(F.col("IsReturnPriceList"), 1).otherwise(0),
        }
    )

# COMMAND ----------

# DBTITLE 1,Cegedim Transformations
if datasource == Datasource.CEGEDIM:
    df = source_df.withColumnsRenamed()

# COMMAND ----------

# DBTITLE 1,Universal Transformations
if datasource == Datasource.UNIVERSAL:
    df = source_df.withColumnsRenamed()

# COMMAND ----------

# DBTITLE 1,Veeva Transformations
if datasource == Datasource.VEEVA:
    df = source_df.withColumnsRenamed()

# COMMAND ----------

# DBTITLE 1,Common Transformations
df = df.withColumn("Source", F.lit(datasource.gold_value))

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.rename_columns(df)
df = target_entity_manager.entity_transformer.add_partition_code(df)
df = target_entity_manager.entity_transformer.derive_columns(df)
df = target_entity_manager.entity_transformer.add_missing_columns(df)
df = target_entity_manager.entity_transformer.apply_defaults(df)

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

# DBTITLE 1,Add Audit Columns & Rearrange Columns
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
