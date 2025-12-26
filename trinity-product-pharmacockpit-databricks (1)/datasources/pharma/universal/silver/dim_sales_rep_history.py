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

entity_id = "dim_sales_rep_history"
refresh_mode = dbutils.widgets.get("refresh_mode")
semantic_hash_columns = [
    "sales_rep_src_id",
    "user_name",
    "first_name",
    "last_name",
    "display_name",
    "email",
    "external_id",
    "sales_rep_status",
    "sales_team_name",
    "sales_rep_profile",
    "manager_src_id",
    "country_code",
    "channel",
]
dim_key = "sales_rep_src_id"

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def prepare_versions_full(df, semantic_hash_columns, dim_key):
    # Convert LastModifiedDate to date for consistency
    if "last_modified_date_tmp" not in df.columns:
        df = df.withColumn(
            "last_modified_date_tmp",
            F.to_date("last_modified_date"),
        )
    if "id_exists_in_history" not in df.columns:
        df = df.withColumn("id_exists_in_history", F.lit(False))

    # Compute semantic hash
    df = df.withColumn(
        "semantic_hash",
        F.sha2(
            F.concat_ws(
                "|",
                *[
                    F.coalesce(F.col(c).cast("string"), F.lit(""))
                    for c in semantic_hash_columns
                ]
            ),
            256,
        ),
    )

    # Add versioning columns
    w = W.partitionBy(dim_key).orderBy("last_modified_date_tmp", "date_id")
    df = (
        df.withColumn("prev_semantic_hash", F.lag("semantic_hash").over(w))
        .withColumn(
            "version_change",
            F.when(
                F.col("prev_semantic_hash").isNull()
                | (F.col("semantic_hash") != F.col("prev_semantic_hash")),
                1,
            ).otherwise(0),
        )
        .withColumn(
            "version_group",
            F.sum("version_change").over(
                W.partitionBy(dim_key)
                .orderBy("last_modified_date_tmp", "date_id")
                .rowsBetween(W.unboundedPreceding, 0)
            ),
        )
    )

    # Compute start_date and max date per version
    version_meta_df = df.groupBy(dim_key, "version_group").agg(
        F.min("last_modified_date_tmp").alias("start_date"),
        F.min(F.to_date("created_date")).alias("min_created_date"),
        F.max(F.to_date("date_id", "yyyyMMdd")).alias("max_date_in_group"),
        F.first("id_exists_in_history").alias("id_exists_in_history"),
    )

    # Set the first start_date to 2010-01-01, in full mode
    version_meta_df = version_meta_df.withColumn(
        "start_date",
        F.when(
            (F.row_number().over(W.partitionBy(dim_key).orderBy("start_date")) == 1)
            & (F.col("id_exists_in_history") == False),
            F.coalesce(
                F.col("min_created_date"),
                F.to_date(F.lit("2010-01-01"), "yyyy-MM-dd"),
            ),
        ).otherwise(F.col("start_date")),
    )

    # Get latest record per version group
    latest_record_df = df.withColumn(
        "row_num",
        F.row_number().over(
            W.partitionBy(dim_key, "version_group").orderBy(
                F.col("last_modified_date_tmp").desc(), F.col("date_id").desc()
            )
        ),
    ).filter(F.col("row_num") == 1)

    # Join version meta with latest records
    scd_2_df = latest_record_df.join(
        version_meta_df, on=[dim_key, "version_group"], how="inner"
    )

    # Get max last_modified_date for each dim_key
    max_date_df = df.groupBy(dim_key).agg(
        F.max("last_modified_date_tmp").alias("max_date_id")
    )
    scd_2_df = scd_2_df.join(max_date_df, on=dim_key, how="left")

    # Determine end_date, is_current, is_latest
    w2 = W.partitionBy(dim_key).orderBy("start_date")
    scd_2_df = (
        scd_2_df.withColumn("next_start_date", F.lead("start_date").over(w2))
        .withColumn(
            "end_date",
            F.when(
                F.col("next_start_date").isNull(), F.to_date(F.lit("9999-12-31"))
            ).otherwise(
                F.least(
                    F.expr("date_sub(next_start_date, 1)"), F.col("max_date_in_group")
                )
            ),
        )
        .withColumn("is_current", F.col("end_date") == F.to_date(F.lit("9999-12-31")))
    )

    # removing any record which has end_date < start_date
    scd_2_df = scd_2_df.filter("start_date <= end_date").withColumn(
        "is_latest",
        (
            F.row_number().over(
                W.partitionBy(dim_key).orderBy(F.col("start_date").desc())
            )
            == 1
        ),
    )

    return scd_2_df

# COMMAND ----------

def prepare_versions_incremental(df, target, semantic_hash_columns, dim_key):
    # Convert LastModifiedDate to date for consistency
    df = df.withColumn("last_modified_date_tmp", F.to_date("last_modified_date"))

    # Current active records
    current_active = target.filter(F.col("is_current") == True).withColumn(
        "last_modified_date_tmp", F.to_date(F.col("start_date"))
    )

    # Union current active + incremental
    df_union = df.unionByName(current_active, allowMissingColumns=True)

    df_union = (
        df_union.join(current_active, on=dim_key, how="left_anti")
        .withColumn("id_exists_in_history", F.lit(False))
        .unionByName(
            df_union.join(current_active, on=dim_key, how="left_semi").withColumn(
                "id_exists_in_history", F.lit(True)
            )
        )
    )
    # Re-run prepare_versions_full for impacted keys
    impacted_keys = df.select(dim_key).distinct()
    df_impacted = df_union.join(impacted_keys, on=dim_key, how="left_semi")
    updated_versions = prepare_versions_full(
        df_impacted.drop("start_date", "end_date", "is_current", "is_latest"),
        semantic_hash_columns,
        dim_key,
    )

    return updated_versions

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

target = silver_entity_manager.entity_reader.read() if is_incremental else None

# Renaming columns
df = silver_entity_manager.entity_transformer.rename_columns(df)
# Cast datatypes
df = silver_entity_manager.entity_transformer.cast_datatype(df)

# COMMAND ----------

if not df:
    dbutils.notebook.exit(
        f"DATA_NOT_FOUND: No data was found on raw layer for {entity_id}"
    )

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = df.withColumn("sales_rep_src_id", F.upper(F.col("sales_rep_src_id")))
if is_incremental:
    df = prepare_versions_incremental(df, target, semantic_hash_columns, dim_key)
else:
    df = prepare_versions_full(df, semantic_hash_columns, dim_key)

# COMMAND ----------

logger.info(f"Write mode is: {write_mode}")

# COMMAND ----------

# Add audit columns
df = silver_entity_manager.entity_transformer.add_audit_columns(df)

# Select only configured columns
df = silver_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Load

# COMMAND ----------

silver_entity_manager.entity_writer.write(df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
