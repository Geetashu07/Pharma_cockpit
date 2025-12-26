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
# MAGIC # Constants

# COMMAND ----------

datasource_config = LakehouseConfig(
    id=Datasource.CEGEDIM,
    data_sub_domain=DataSubDomain.PHARMA,
)

entity_id = "dim_employee_history"
refresh_mode = RefreshMode("full")

semantic_hash_columns = [
    "employee_id",
    "manager_employee_id",
    "country",
    "status",
    "external_id_1",
    "external_id_2",
    "display_name",
    "first_name",
    "last_name",
    "email_address",
    "team_name",
]
dim_key = "employee_id"

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def prepare_versions(df, semantic_hash_columns, dim_key):
    # Add semantic hash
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

    # Add versioning logic
    df = (
        df.withColumn(
            "prev_semantic_hash",
            F.lag("semantic_hash").over(W.partitionBy(dim_key).orderBy("date_id")),
        )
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
                .orderBy("date_id")
                .rowsBetween(W.unboundedPreceding, 0)
            ),
        )
    )

    # Compute start_date and max date in version group
    version_starts_df = df.groupBy(dim_key, "version_group").agg(
        F.min(F.to_date("date_id", "yyyyMMdd")).alias("start_date"),
        F.max(F.to_date("date_id", "yyyyMMdd")).alias("max_date_in_group"),
    )

    # Set first start_date to fixed value
    version_starts_df = version_starts_df.withColumn(
        "start_date",
        F.when(
            F.row_number().over(W.partitionBy(dim_key).orderBy("start_date")) == 1,
            F.to_date(F.lit("2010-01-01"), "yyyy-MM-dd"),
        ).otherwise(F.col("start_date")),
    )

    # Get latest record per version_group
    latest_record_per_version_df = df.withColumn(
        "row_num",
        F.row_number().over(
            W.partitionBy(dim_key, "version_group").orderBy(F.col("date_id").desc())
        ),
    ).filter(F.col("row_num") == 1)

    # Join with version start and max date info
    scd_2_df = latest_record_per_version_df.join(
        version_starts_df, on=[dim_key, "version_group"], how="inner"
    )

    # Get max overall date per entity
    max_date_df = df.groupBy(dim_key).agg(
        F.max(F.to_date("date_id", "yyyyMMdd")).alias("max_date_id")
    )

    scd_2_df = scd_2_df.join(max_date_df, on=dim_key, how="left")

    # Final SCD2 logic
    scd_2_df = (
        scd_2_df.withColumn(
            "next_start_date",
            F.lead("start_date").over(W.partitionBy(dim_key).orderBy("start_date")),
        )
        .withColumn(
            "end_date",
            F.when(F.col("next_start_date").isNull(), F.col("max_date_id")).otherwise(
                F.least(
                    F.expr("date_sub(next_start_date, 1)"), F.col("max_date_in_group")
                )
            ),
        )
        .withColumn("is_current", F.col("end_date") == F.col("max_date_id"))
        .withColumn(
            "is_latest",
            (
                F.row_number().over(
                    W.partitionBy(dim_key).orderBy(F.col("start_date").desc())
                )
                == 1
            ),
        )
    )
    return scd_2_df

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
target = silver_entity_manager.entity_reader.read()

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

df = silver_entity_manager.entity_transformer.derive_columns(df)

new_salesforce_dim_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_cegedim_bronze", "new_salesforce_dim"
)
latest_salesrep_df = (
    new_salesforce_dim_df.select(
        "*",
        F.row_number()
        .over(W.partitionBy("EMPLOYEE_ID").orderBy("date_id"))
        .alias("dups_rank"),
    )
    .where("dups_rank = 1")
    .drop("dups_rank")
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
    df.filter("country is not null")
    .join(
        new_salesforce_dim_df.alias("empl"), on=["employee_id", "date_id"], how="left"
    )
    .join(
        new_salesforce_dim_df.alias("man"),
        on=[
            F.col("empl.MANAGER_ALIGNMENT_ID") == F.col("man.ALIGNMENT_ID"),
            (F.col("empl.date_id") == F.col("man.date_id")),
        ],
        how="left",
    )
    .join(latest_salesrep_df.alias("rep"), on="EMPLOYEE_ID", how="left")
    .select(
        df["*"],
        F.col("man.EMPLOYEE_ID").alias("manager_employee_id"),
        F.col("empl.team_name"),
    )
)

# COMMAND ----------

df = prepare_versions(df, semantic_hash_columns, dim_key)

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
