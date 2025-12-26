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
    id=Datasource.CEGEDIM,
    data_sub_domain=DataSubDomain.PHARMA,
)

entity_id = "fact_vision"
refresh_mode = RefreshMode("full")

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
    lakehouse_id=Datasource.CEGEDIM,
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
xref_fact_dim_vision_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_cegedim_bronze", "xref_fact_dim_vision"
)
vision_survey_question_dim_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_cegedim_bronze", "vision_survey_question_dim"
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

df = (
    df.filter("OPERATION_FLAG = 'R'")
    .join(xref_fact_dim_vision_df, on="XREF_FACT_DIM_KEY", how="inner")
    .select(
        df["*"],
        xref_fact_dim_vision_df["EVENT_ID"],
        xref_fact_dim_vision_df["SALESFORCE_ID"],
        xref_fact_dim_vision_df["CUSTOMER_ID"],
        xref_fact_dim_vision_df["SURVEY_ID"],
        xref_fact_dim_vision_df["PERIOD_ID"],
        xref_fact_dim_vision_df["VISION_RESPONSE"],
        xref_fact_dim_vision_df["EMPLOYEE_ID"],
        xref_fact_dim_vision_df["SURVEY_QUESTION_ID"],
    )
    .unionByName(
        df.join(xref_fact_dim_vision_df, on="XREF_FACT_DIM_KEY", how="inner")
        .join(vision_survey_question_dim_df, on="SURVEY_QUESTION_ID", how="inner")
        .select(
            df["*"],
            xref_fact_dim_vision_df["EVENT_ID"],
            xref_fact_dim_vision_df["SALESFORCE_ID"],
            xref_fact_dim_vision_df["CUSTOMER_ID"],
            xref_fact_dim_vision_df["SURVEY_ID"],
            xref_fact_dim_vision_df["PERIOD_ID"],
            xref_fact_dim_vision_df["VISION_RESPONSE"],
            xref_fact_dim_vision_df["EMPLOYEE_ID"],
            xref_fact_dim_vision_df["SURVEY_QUESTION_ID"],
            vision_survey_question_dim_df["RESPONSE_WEIGHT"],
        )
        .filter("MEASURE_NAME = 'VISION_SCORE'")
        .drop("MEASURE_NAME", "MEASURE_VALUE")
        .withColumn("MEASURE_NAME", F.lit("VISION_WEIGHT"))
        .withColumnRenamed("RESPONSE_WEIGHT", "MEASURE_VALUE")
    )
)

df = (
    df.filter(
        "MEASURE_NAME in ('VISION_SCORE', 'VISION_REP_CHECK', 'VISION_WEIGHT', 'MSL_VISION_FULLY_STOCKED')"
    )
    .withColumn("MEASURE_VALUE", df["MEASURE_VALUE"].cast("decimal(18,4)"))
    .groupBy(
        [col for col in df.columns if col not in ("MEASURE_NAME", "MEASURE_VALUE")]
    )
    .pivot("MEASURE_NAME")
    .sum("MEASURE_VALUE")
)
df = df.groupBy("XREF_FACT_DIM_KEY").agg(
    F.max("DATE_KEY").alias("DATE_KEY"),
    F.max("OPERATION_FLAG").alias("OPERATION_FLAG"),
    F.max("EVENT_ID").alias("EVENT_ID"),
    F.max("SALESFORCE_ID").alias("SALESFORCE_ID"),
    F.max("CUSTOMER_ID").alias("CUSTOMER_ID"),
    F.max("SURVEY_ID").alias("SURVEY_ID"),
    F.max("PERIOD_ID").alias("PERIOD_ID"),
    F.max("VISION_RESPONSE").alias("VISION_RESPONSE"),
    F.max("EMPLOYEE_ID").alias("EMPLOYEE_ID"),
    F.max("SURVEY_QUESTION_ID").alias("SURVEY_QUESTION_ID"),
    F.max("VISION_SCORE").alias("VISION_SCORE"),
    F.max("VISION_REP_CHECK").alias("VISION_REP_CHECK"),
    F.max("VISION_WEIGHT").alias("VISION_WEIGHT"),
    F.max("MSL_VISION_FULLY_STOCKED").alias("MSL_VISION_FULLY_STOCKED"),
    F.max("tenant_id").alias("tenant_id"),
    F.max("month_id").alias("month_id"),
    F.max("date_id").alias("date_id"),
    F.max("trinity_raw_file_path").alias("trinity_raw_file_path"),
    F.max("trinity_raw_file_name").alias("trinity_raw_file_name"),
)

# COMMAND ----------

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
