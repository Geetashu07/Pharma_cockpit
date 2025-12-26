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

def set_effective_dates_and_flags(df):
    # During incrmental refresh, we select latest records from silver and union them with current df
    # So there could be two rows for same semantic hash. The start date in such a case would be minimum of start_date
    # If a new semantic hash has been generated today for an id, then minimum of latest modified date is set as start date
    start_dates = df.groupBy("semantic_hash").agg(
        F.min(F.col("start_date")).alias("min_start_date"),
        F.to_date(F.min(F.col("date_id")), "yyyyMMdd").alias("min_curr_date"),
        F.max(F.col("date_id")).alias("date_id"),
    )

    # Join back the start_dates with the original dataframe to assign start_date per record
    df = df.join(start_dates, on=["semantic_hash", "date_id"], how="inner")
    df = df.withColumn(
        "start_date",
        F.coalesce(F.col("min_start_date"), F.col("min_curr_date")),
    )

    # Set a default future end_date indicating current/active records
    max_curr_date_id = df.agg(F.max(F.col("date_id"))).collect()[0][0]

    df = df.withColumn(
        "end_date",
        F.when(F.col("date_id") == F.lit(max_curr_date_id), F.lit("9999-12-31"))
        .otherwise(F.to_date(F.col("date_id"), "yyyyMMdd"))
        .cast("date"),
    )

    # Define window to partition data by ID and country, ordered by date_id
    window_spec = W.partitionBy(*["pos_code", "country_code"]).orderBy(
        F.col("start_date"), F.col("date_id")
    )

    df = (
        df.withColumn(
            "row_num", F.row_number().over(window_spec)
        )  # Row numbers within each group
        .withColumn(
            # When there is an update in any of the account's atribute, the last modified date is updated
            # Hence as a result, semantic hash key (id and set of attributes that we are tracking) changes naturally
            # So, for a semantic hashkey, the end date is set as 1 day less than the next start date
            # Since at this point of execution, only distinct semantic hashkeys exist for an id,
            # finding next start date on id, country window will help us setting the end_date correctly
            "next_start_date",
            F.lead("start_date", 1).over(window_spec),
        )
        .withColumn(
            "end_date",
            F.coalesce(F.expr("next_start_date - interval 1 day"), F.col("end_date")),
        )
        .withColumn(
            "is_current",
            # Mark record as current if end_date is set to far future
            F.col("end_date") == F.lit("9999-12-31"),
        )
        .drop("next_start_date", "row_num")  # Drop intermediate columns
    )

    # Identify the latest record for each (id, country_code) pair by max(end_date)
    id_country_max_end_dates = (
        df.groupBy("pos_code", "country_code")
        .agg(F.max("end_date").alias("end_date"))
        .withColumn("is_latest", F.lit(True))
    )  # Mark these records as latest

    # Join back to mark is_latest flag in original dataframe
    df = (
        df.drop("is_latest")
        .join(
            id_country_max_end_dates,
            on=["pos_code", "country_code", "end_date"],
            how="left",
        )
        .withColumn(
            "is_latest",
            F.coalesce(F.col("is_latest"), F.lit(False)),  # Fill nulls with False
        )
    )

    return df

# COMMAND ----------

def append_previous_semantichash_from_target(target, source):
    # Filter to only latest records in target and mark them as existing in history
    latest_target = target.filter(F.col("is_latest"))

    # Select distinct keys
    existing_ids = latest_target.select("pos_code", "country_code").distinct()

    # Mark source rows that have matching historical ID as existing in history
    enriched_source = source.join(
        existing_ids, on=["pos_code", "country_code"], how="left"
    )

    # Union source + filtered target (latest only)
    return latest_target.unionByName(enriched_source)

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.NEWSPAGE_HC,
    entity_id="rb02_geotree_history",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = df.filter((F.col("POSCode").isNotNull()) & (F.col("POSCode") != "-"))

df = silver_entity_manager.entity_transformer.derive_columns(df)
df = silver_entity_manager.entity_transformer.rename_columns(df)

for config in silver_entity_manager.entity_config.columns:
    if config.name not in df.columns:
        df = df.withColumn(config.name, F.lit(None))

df = silver_entity_manager.entity_transformer.select_columns(df)
df = silver_entity_manager.entity_transformer.cast_datatype(df)

# COMMAND ----------

if is_incremental:
    df = append_previous_semantichash_from_target(target, df)

df = set_effective_dates_and_flags(df)

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.select_columns(df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
