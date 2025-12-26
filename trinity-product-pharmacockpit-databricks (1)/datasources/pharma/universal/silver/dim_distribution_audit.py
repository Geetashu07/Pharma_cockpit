# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os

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

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

datasource_config = LakehouseConfig(
    id=Datasource.UNIVERSAL,
    data_sub_domain=DataSubDomain.PHARMA,
)

entity_id = "dim_distribution_audit"
refresh_mode = dbutils.widgets.get("refresh_mode")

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
    lakehouse_id=Datasource.UNIVERSAL,
    entity_id=entity_id,
    layer_id=Layer.SILVER,
)

qualified_target_table_name = silver_entity_manager.qualified_table_name
write_mode = (
    WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL.value else None
)
is_incremental = refresh_mode == RefreshMode.INCREMENTAL.value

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

# Add audit columns
df = silver_entity_manager.entity_transformer.add_audit_columns(df)
# Renaming columns
df = silver_entity_manager.entity_transformer.rename_columns(df)
# Select only configured columns
df = silver_entity_manager.entity_transformer.select_columns(df)
# Cast datatypes
df = silver_entity_manager.entity_transformer.cast_datatype(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Load

# COMMAND ----------

silver_entity_manager.entity_writer.write(df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
