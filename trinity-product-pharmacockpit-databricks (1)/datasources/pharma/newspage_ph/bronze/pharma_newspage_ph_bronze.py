# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pharma import (
    Datasource,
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

datasource_config = LakehouseConfig(
    id=Datasource.NEWSPAGE_PH,
    data_sub_domain=DataSubDomain.PHARMA,
)

bronze_entities = datasource_config.get_entity_ids(Layer.BRONZE)

# COMMAND ----------

dbutils.widgets.dropdown("entity_id", bronze_entities[0], bronze_entities)
dbutils.widgets.dropdown(
    "refresh_mode", RefreshMode.FULL.value, RefreshMode.values()
)
dbutils.widgets.text("backfill_start_date", "", label="yyyy-MM-dd")
dbutils.widgets.text(
    "backfill_end_date", datetime.now().strftime("%Y-%m-%d"), label="yyyy-MM-dd"
)

# COMMAND ----------

entity_id = dbutils.widgets.get("entity_id")
refresh_mode = dbutils.widgets.get("refresh_mode")
backfill_start_date = dbutils.widgets.get("backfill_start_date")
backfill_end_date = dbutils.widgets.get("backfill_end_date")

# COMMAND ----------

refresh_mode = RefreshMode(refresh_mode)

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

bronze_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_PH,
    entity_id=entity_id,
    layer_id=Layer.BRONZE,
)

qualified_target_table_name = bronze_entity_manager.qualified_table_name
write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None
is_incremental = refresh_mode == RefreshMode.INCREMENTAL
is_backfill = False

if backfill_start_date and is_incremental:
    is_backfill = True
    backfill_start_date = datetime.strptime(backfill_start_date, "%Y-%m-%d")
    backfill_end_date = (
        datetime.strptime(backfill_end_date, "%Y-%m-%d")
        if backfill_end_date
        else datetime.now()
    )

# COMMAND ----------

logger.info(f"Running load for {qualified_target_table_name}")

if is_incremental:
    logger.info(f"Running in incremental refresh mode")
    if is_backfill:
        logger.info(
            f"Will attempt to backfill from {backfill_start_date} until {backfill_end_date}"
        )
else:
    logger.info(f"Running in full refresh mode")

# COMMAND ----------

# MAGIC %md
# MAGIC # Read source data

# COMMAND ----------

# Get the source data - will use autoloader based on config
df = bronze_entity_manager.entity_reader.read_source(
    incremental=is_incremental,
    incremental_start_time=backfill_start_date if is_backfill else None,
    incremental_end_time=backfill_end_date if is_backfill else None,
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

# adding default columns
df = bronze_entity_manager.entity_transformer.add_missing_columns(df)
df = bronze_entity_manager.entity_transformer.apply_defaults(df)

# derive column expressions
df = bronze_entity_manager.entity_transformer.derive_columns(df)

# Add audit columns
df = bronze_entity_manager.entity_transformer.add_audit_columns(df)

df = bronze_entity_manager.entity_transformer.enforce_not_nulls(df)

df = bronze_entity_manager.entity_transformer.dedup(df)

# Select only configured columns
df = bronze_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Load

# COMMAND ----------

bronze_entity_manager.entity_writer.write(df, mode=write_mode)

# COMMAND ----------

# MAGIC %md
# MAGIC # Clean & Optimize

# COMMAND ----------

# Clean staging area in case of autoloader
if (
    bronze_entity_manager.entity_reader.source_read_strategy.STRATEGY_NAME
    == ReadStrategy.AUTOLOADER
):
    bronze_entity_manager.entity_reader.source_read_strategy.clean_staging()
    if is_backfill:
        bronze_entity_manager.entity_reader.source_read_strategy.reset_checkpoint()

# COMMAND ----------

bronze_entity_manager.entity_writer.optimize()

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
