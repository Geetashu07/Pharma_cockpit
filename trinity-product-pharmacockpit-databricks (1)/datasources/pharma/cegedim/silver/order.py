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

entity_id = "fact_order"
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
xref_fact_dim_order_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_cegedim_bronze", "xref_fact_dim_order"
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

df = df.join(xref_fact_dim_order_df, on="XREF_FACT_DIM_KEY", how="inner").select(
    df["*"],
    xref_fact_dim_order_df["PRODUCT_ID"],
    xref_fact_dim_order_df["CUSTOMER_ID"],
    xref_fact_dim_order_df["EVENT_ID"],
    xref_fact_dim_order_df["SALESFORCE_ID"],
    xref_fact_dim_order_df["DISTRIBUTION_ID"],
    xref_fact_dim_order_df["INVOICE_NUMBER"],
    xref_fact_dim_order_df["ORDER_NUMBER"],
    xref_fact_dim_order_df["ORDER_DATE"],
    xref_fact_dim_order_df["INVOICE_DATE"],
    xref_fact_dim_order_df["ORDER_DELIVERY_ID"],
    xref_fact_dim_order_df["HEADER_STATUS"],
    xref_fact_dim_order_df["DELIVERY_STATUS"],
    xref_fact_dim_order_df["PERIOD_ID"],
    xref_fact_dim_order_df["ORDER_HEADER_ID"],
    xref_fact_dim_order_df["EXTERNAL_OH_ID_1"],
    xref_fact_dim_order_df["EXTERNAL_OD_ID_1"],
    xref_fact_dim_order_df["EXTERNAL_ORDER_NUMBER"],
    xref_fact_dim_order_df["ORDER_TYPE"],
    xref_fact_dim_order_df["EMPLOYEE_ID"],
).filter("date_key is not null")

df = (
    df.filter(
        "MEASURE_NAME in ('ORD_GROSS_VAL', 'ORD_DISC_VAL', 'ORD_NET_VAL', 'ORD_QUANTITY', 'ORD_QTY_FREE')"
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
    F.max("PRODUCT_ID").alias("PRODUCT_ID"),
    F.max("CUSTOMER_ID").alias("CUSTOMER_ID"),
    F.max("EVENT_ID").alias("EVENT_ID"),
    F.max("SALESFORCE_ID").alias("SALESFORCE_ID"),
    F.max("DISTRIBUTION_ID").alias("DISTRIBUTION_ID"),
    F.max("INVOICE_NUMBER").alias("INVOICE_NUMBER"),
    F.max("ORDER_NUMBER").alias("ORDER_NUMBER"),
    F.max("ORDER_DATE").alias("ORDER_DATE"),
    F.max("INVOICE_DATE").alias("INVOICE_DATE"),
    F.max("ORDER_DELIVERY_ID").alias("ORDER_DELIVERY_ID"),
    F.max("HEADER_STATUS").alias("HEADER_STATUS"),
    F.max("DELIVERY_STATUS").alias("DELIVERY_STATUS"),
    F.max("PERIOD_ID").alias("PERIOD_ID"),
    F.max("ORDER_HEADER_ID").alias("ORDER_HEADER_ID"),
    F.max("EXTERNAL_OH_ID_1").alias("EXTERNAL_OH_ID_1"),
    F.max("EXTERNAL_OD_ID_1").alias("EXTERNAL_OD_ID_1"),
    F.max("EXTERNAL_ORDER_NUMBER").alias("EXTERNAL_ORDER_NUMBER"),
    F.max("ORDER_TYPE").alias("ORDER_TYPE"),
    F.max("EMPLOYEE_ID").alias("EMPLOYEE_ID"),
    F.max("OPERATION").alias("OPERATION"),
    F.max("ORD_GROSS_VAL").alias("ORD_GROSS_VAL"),
    F.max("ORD_DISC_VAL").alias("ORD_DISC_VAL"),
    F.max("ORD_NET_VAL").alias("ORD_NET_VAL"),
    F.max("ORD_QUANTITY").alias("ORD_QUANTITY"),
    F.max("ORD_QTY_FREE").alias("ORD_QTY_FREE"),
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
