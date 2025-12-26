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

# df = spark.createDataFrame((["20250101"]), ["dates"])
# df.display()
# df = df.withColumn("dates", F.to_date("dates", "yyyyMMdd"))
# df.display()

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def basic_transformations(df, entity_manager):

    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.rename_columns(df)

    for config in entity_manager.entity_config.columns:
        if config.name not in df.columns:
            df = df.withColumn(config.name, F.lit(None))
    
    df = entity_manager.entity_transformer.select_columns(df)
    df = silver_entity_manager.entity_transformer.cast_datatype(df)

    return df

# COMMAND ----------

def set_effective_dates_and_flags(df):

    id_hash_dates_df = df.selectExpr("id", "country_code", "semantic_hash", "CAST(last_modified_date as date) AS last_modified_date", "date_id").dropDuplicates()


    semantic_hash_dates = id_hash_dates_df.groupBy("id", "country_code", "semantic_hash").agg(
        F.min("last_modified_date").cast('date').alias("earliest_last_modified_date"),
        F.max("date_id").alias("latest_date_id")
    ).withColumn(
        "new_end_date", F.to_date(F.col("latest_date_id"), "yyyyMMdd") # to correct
    )

    df = (df.alias("df")
            .join(
                semantic_hash_dates.alias("semantic_hash_dates"), 
                (
                    (F.col("df.semantic_hash") == F.col("semantic_hash_dates.semantic_hash"))
                    & (F.col("df.date_id") == F.col("semantic_hash_dates.latest_date_id"))
                    & (F.col("df.country_code") == F.col("semantic_hash_dates.country_code"))
                ), 
                how="inner"
            ).selectExpr(
                "df.*",
                "semantic_hash_dates.earliest_last_modified_date",
                "semantic_hash_dates.new_end_date"
            )
            )


    df = df.withColumn(
        "start_date",
        F.coalesce(F.col("start_date"), F.col("earliest_last_modified_date")),
    ).withColumn(
        "end_date",
        F.greatest(F.col("end_date"), F.col("new_end_date"))
    ).drop("earliest_last_modified_date", "new_end_date")

    # Define window to partition data by ID and country_code, ordered by date_id
    window_spec = W.partitionBy(F.col("user_id"), F.col("country_code")).orderBy(F.col("start_date"))

    df = (
        df.withColumn(
            # When there is an update in any of the account's atribute, the last modified date is updated
            # Hence as a result, semantic hash key (id and set of attributes that we are tracking) changes naturally
            # So, for a semantic hashkey, the end date is set as 1 day less than the next start date
            # Since at this point of execution, only distinct semantic hashkeys exist for an id,
            # finding next start date on id, country_code window will help us setting the end_date correctly
            "prev_end_date",
            F.lag("end_date", 1).over(window_spec),
        )
        .withColumn(
            "start_date",
            # end_date is one day before next_start_date or existing end_date if next_start_date is null
            F.when(
                (F.col("start_date") == F.col("prev_end_date")) & (F.expr("prev_end_date + interval 1 day") <= F.col('end_date')),
                F.expr("prev_end_date + interval 1 day")
            ).otherwise(F.col("start_date"))
        )
    )

    # Identify the latest record for each (id) pair by max(end_date)
    id_max_end_dates = (
        df.groupBy("user_id", "country_code")
        .agg(F.max("end_date").alias("end_date"))
        .withColumn("is_latest", F.lit(True))
    )  # Mark these records as latest

    max_end_date = str(df.agg(F.max("end_date")).collect()[0][0])

    # Join back to mark is_latest flag in original dataframe
    df = (
        df.drop("is_latest", "is_current")
        .join(
            id_max_end_dates, on=["user_id", "country_code", "end_date"], how="left"
        )
        .withColumn(
            "is_latest",
            F.coalesce(F.col("is_latest"), F.lit(False)),  # Fill nulls with False
        ).withColumn(
            "end_date",
            F.when(
                F.col("end_date") == F.lit(max_end_date),
                F.lit("9999-12-31").cast("date")
            ).otherwise(F.col("end_date"))
        ).withColumn(
            "is_current",
            F.col("end_date") == F.lit("9999-12-31")
        )
    )


    return df

# COMMAND ----------

def append_previous_semantichash_from_target(target, source):
    # Filter to only latest records in target and mark them as existing in history
    latest_target = target.filter(F.col("is_latest")).withColumn(
        "id_exists_in_history", F.lit(True)
    )

    # Select distinct keys
    existing_ids = latest_target.select(
        "id", "country_code", "id_exists_in_history"
    ).distinct()

    # Mark source rows that have matching historical ID as existing in history
    enriched_source = source.join(
        existing_ids, on=["id", "country_code"], how="left"
    ).withColumn(
        "id_exists_in_history", F.coalesce(F.col("id_exists_in_history"), F.lit(False))
    )

    # Union source + filtered target (latest only)
    return latest_target.unionByName(enriched_source)

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="user_territory_history",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

if not is_incremental:
    userterritorysf_silver_entity_manager = EntityManager(
        lakehouse_id=Datasource.VEEVA,
        entity_id="userterritorysf",
        layer_id=Layer.SILVER,
    )
    userterritorysf_df = userterritorysf_silver_entity_manager.entity_reader.read_source(incremental=False)

    # to update ids
    territory2_silver_entity_manager = EntityManager(
        lakehouse_id=Datasource.VEEVA,
        entity_id="territory2",
        layer_id=Layer.SILVER,
    )
    territory2_df = territory2_silver_entity_manager.entity_reader.read_source(incremental=False)

sales_rep_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="sales_rep_history",
    layer_id=Layer.SILVER,
)

sales_rep_history_df = sales_rep_silver_entity_manager.entity_reader.read()

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = basic_transformations(df, silver_entity_manager)

if not is_incremental:
    userterritorysf_df = basic_transformations(userterritorysf_df, userterritorysf_silver_entity_manager)
    df = df.unionByName(userterritorysf_df, allowMissingColumns=True)

    territory2_df = territory2_df.selectExpr(
        "Territory1Id__c AS territory_id",
        "Id as territory_id_new",
        "'main' as territory",
        "date_id",
    ).unionByName(
        territory2_df.selectExpr(
            "ParentTerritory1Id__c AS territory_id",
            "ParentTerritory2Id AS territory_id_new",
            "'parent' as territory",
            "date_id",
        )
    )

    window_spec = W.partitionBy(F.col("territory_id")).orderBy(F.col("territory").asc(), F.col("date_id").desc())

    territory2_df = territory2_df.withColumn("row_num", F.row_number().over(window_spec)).filter(F.col("row_num") == 1).drop("row_num", "date_id", "territory")

sales_rep_history_df = sales_rep_history_df.filter(F.col("is_latest"))

df = df.drop("country_code").alias("df").join(
    sales_rep_history_df.select("id", "country_code").alias("salesrep"), 
    F.col("df.user_id") == F.col("salesrep.id"), 
    how="left").selectExpr(
        "df.*",
        "salesrep.country_code"
    )

# COMMAND ----------

if is_incremental:
    df = append_previous_semantichash_from_target(
    target, df)

if "id_exists_in_history" not in df.columns:
    df = df.withColumn("id_exists_in_history", F.lit(False))

df = set_effective_dates_and_flags(df)

if not is_incremental:
    df = df.join(territory2_df, on=["territory_id"], how="left")
    df = df.withColumn("territory_id", F.coalesce(F.col("territory_id_new"), F.col("territory_id"))).drop("territory_id_new")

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
