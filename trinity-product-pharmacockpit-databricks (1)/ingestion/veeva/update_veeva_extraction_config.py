# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pyspark.sql import functions as F
from pyspark.sql.window import Window as W
from pyspark.sql.utils import AnalysisException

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

dbutils.widgets.text("bronze_entities", "")
dbutils.widgets.multiselect("tenant_ids", "NA133", ["UM5", "NA133"])
dbutils.widgets.text("date_id", "")

# COMMAND ----------

bronze_entities = list(set([entity.strip() for entity in dbutils.widgets.get("bronze_entities").split(",")]))
tenant_ids = [tenant_id.strip() for tenant_id in dbutils.widgets.get("tenant_ids").split(",")]
date_id = dbutils.widgets.get("date_id")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def update_veeva_extraction_config_table(bronze_entities, tenant_ids, date_id, base_vol_path, target, config_entity_manager):
    """
    Updates the target Delta table with the latest extraction timestamps.
    """

    configs_to_update = []

    for tenant_id in tenant_ids:
        
        entity_tscol = {
            row. bronze_entity: row.timestamp_column
            for row in
            target.filter(f"source = '{tenant_id}'").collect()
        }

        for bronze_entity in bronze_entities:
            # Skip configs without a timestamp column
            if bronze_entity not in entity_tscol or not entity_tscol[bronze_entity]:
                continue

            # 1. Construct the path
            path = os.path.join(
                base_vol_path,
                bronze_entity,
                f"tenant_id={tenant_id}",
                f"month_id={date_id[:6]}",
                f"date_id={date_id}"
            )

            # 2. Extract max timestamp (with error handling)
            try:
                df = (spark.read
                    .option("header", True)
                    .option("mergeSchema", True)
                    .parquet(path))
                
                # Get the single max value
                last_extraction_timestamp = df.agg(
                    F.max(entity_tscol[bronze_entity])
                ).collect()[0][0]

                if last_extraction_timestamp:
                    configs_to_update.append({
                        "bronze_entity": bronze_entity,
                        "source": tenant_id,
                        "last_extraction_timestamp": last_extraction_timestamp,
                    })

            except AnalysisException as e:
                if "Path does not exist" in str(e):
                    print(f"Skipping {bronze_entity} (Source: {tenant_id}): Path: {path} not found")
                else:
                    print(f"An unexpected Analysis exception occurred: {e}")
                continue
            except Exception as e:
                print(f"An unexpected Python exception occurred: {e}")
                continue

        # 3. Perform Delta Merge if updates exist
        if configs_to_update:

            final_df = spark.createDataFrame(configs_to_update)
            final_df.display()
            config_entity_manager.entity_writer.write(final_df, mode=WriteStrategyMode.MERGE)

        else:
            print("No configurations required updates.")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

if not bronze_entities:
    dbutils.notebook.exit("No new records")

config_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="veeva_extraction_config",
    layer_id=Layer.CONFIG,
)

target = config_entity_manager.entity_reader.read()

if 'all' in bronze_entities:
    bronze_entities = [row.bronze_entity for row in target.select("bronze_entity").distinct().collect()]

schema = config_entity_manager.lakehouse_config.get_uc_schema(layer_id=Layer.RAW)

base_vol_path = config_entity_manager.lakehouse_config.catalog.get_volume_path(schema)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

update_veeva_extraction_config_table(
    bronze_entities, tenant_ids, date_id, base_vol_path, target, config_entity_manager
)
