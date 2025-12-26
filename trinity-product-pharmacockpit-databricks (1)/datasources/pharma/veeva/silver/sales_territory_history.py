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
# MAGIC # Constants

# COMMAND ----------

catalog = CatalogManager.sales_catalog.name
available_countries = [
    "ES",
    "PT",
    "US"
]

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

    id_hash_dates_df = df.selectExpr("id", "semantic_hash", "CAST(last_modified_date as date) AS last_modified_date", "CAST(last_modified_date AS timestamp) AS last_modified_timestamp", "date_id").dropDuplicates()
    
    window_spec = W.partitionBy("id", "last_modified_date").orderBy(F.col("last_modified_timestamp").desc())

    id_hash_dates_df = (id_hash_dates_df.withColumn("row_num", F.row_number().over(window_spec))
                        .filter("row_num = 1")
                        .drop("row_num", "last_modified_timestamp"))


    window_spec = W.partitionBy("id").orderBy("last_modified_date")

    df_sessioned = id_hash_dates_df.withColumn(
        "session_number",
        F.sum(
            F.when(
                F.col("semantic_hash") != F.lag(F.col("semantic_hash"),1).over(window_spec),
                1
            ).otherwise(0)
        ).over(window_spec)
    )

    semantic_hash_dates = df_sessioned.groupBy("id", "semantic_hash", "session_number").agg(
        F.min("last_modified_date").cast('date').alias("earliest_last_modified_date"),
        F.max("last_modified_date").cast("date").alias("latest_last_modified_date"),
        F.max("date_id").alias("latest_date_id")
    )

    id_max_end_date_adjusted = semantic_hash_dates.groupBy("id").agg(
        F.max("latest_last_modified_date").alias("latest_last_modified_date")
    ).withColumn(
        "adjusted_end_date",
        F.lit("9999-12-31").cast("date")
    )

    semantic_hash_dates = semantic_hash_dates.join(
        id_max_end_date_adjusted,
        on = ["id", "latest_last_modified_date"],
        how="left"
    ).withColumn(
        "latest_last_modified_date",
        F.coalesce(F.col("adjusted_end_date"), F.col("latest_last_modified_date"))
    )

    # Join back the start_dates with the original dataframe to assign start_date per record
    df = (df.alias("df")
          .join(
                semantic_hash_dates.alias("semantic_hash_dates"), 
                (
                    (F.col("df.semantic_hash") == F.col("semantic_hash_dates.semantic_hash"))
                    & (F.col("df.date_id") == F.col("semantic_hash_dates.latest_date_id"))
                ), 
                how="inner"
            ).selectExpr(
                "df.*",
                "semantic_hash_dates.earliest_last_modified_date",
                "semantic_hash_dates.latest_last_modified_date"
            )
          )
    
    df = df.withColumn(
        "start_date",
        F.coalesce(F.col("start_date"), F.col("earliest_last_modified_date")),
    ).withColumn(
        "end_date",
        F.greatest(F.col("end_date"), F.col("latest_last_modified_date"))
    ).drop("earliest_last_modified_date", "latest_last_modified_date")

    # Define window to partition data by ID and country, ordered by date_id
    window_spec = W.partitionBy(F.col("id")).orderBy(F.col("start_date"))

    df = (
        df.withColumn(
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
            # end_date is one day before next_start_date or existing end_date if next_start_date is null
            F.coalesce(
                F.expr("next_start_date - interval 1 day"), F.col("end_date")
            )
        )
        .withColumn(
            "is_current",
            # Mark record as current if end_date is set to far future
            F.col("end_date") == F.lit("9999-12-31"),
        ).drop("next_start_date")  # Drop intermediate columns
    )

    # Identify the latest record for each (id) pair by max(end_date)
    id_max_end_dates = (
        df.groupBy("id")
        .agg(F.max("end_date").alias("end_date"))
        .withColumn("is_latest", F.lit(True))
    )  # Mark these records as latest

    # Join back to mark is_latest flag in original dataframe
    df = (
        df.drop("is_latest")
        .join(
            id_max_end_dates, on=["id", "end_date"], how="left"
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

    # Union source + filtered target (latest only)
    return source.unionByName(latest_target)

# COMMAND ----------

def process_entity_df(df, entity_manager, dfs_to_union=[], target=None):
    """
    Applies common transformations to an entity DataFrame.

    Args:
        df: The input Spark DataFrame.
        entity_manager: An object with 'entity_transformer' (having rename_columns, derive_columns)
                        and 'entity_config' (having columns attribute).

    Returns:
        The transformed Spark DataFrame.
    """
    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.rename_columns(df)

    # Ensure all configured columns exist, adding them as null if not
    for config in entity_manager.entity_config.columns:
        if config.name not in df.columns:
            df = df.withColumn(config.name, F.lit(None))

    df = entity_manager.entity_transformer.select_columns(df)
    df = entity_manager.entity_transformer.cast_datatype(df)

    if is_incremental:
        df = append_previous_semantichash_from_target(
        target, df)
    
    for df_to_union in dfs_to_union:
        df = df.unionByName(df_to_union, allowMissingColumns=True)   
    
    df = set_effective_dates_and_flags(df)
    return df


def update_id_column(df, updates, col_name):
    df = df.alias("df").join(
        updates.alias("updates"),
        F.col(f"df.{col_name}") == F.col("updates.id"),
        "left"
    ).selectExpr("df.*", "updates.id_new")
    df = df.withColumn(col_name, F.coalesce(df["id_new"], df[col_name])).drop("id_new")
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="sales_territory_history",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

if not is_incremental:
    salesterritorysf_silver_entity_manager = EntityManager(
        lakehouse_id=Datasource.VEEVA,
        entity_id="salesterritorysf",
        layer_id=Layer.SILVER,
    )
    salesterritorysf_df = salesterritorysf_silver_entity_manager.entity_reader.read_source(incremental=False)

    territory2_silver_entity_manager = EntityManager(
        lakehouse_id=Datasource.VEEVA,
        entity_id="territory2",
        layer_id=Layer.SILVER,
    )
    territory2_df = territory2_silver_entity_manager.entity_reader.read_source(incremental=False)

manually_deleted_ids = spark.table(f"{catalog}.sales_pharma_veeva_silver.manually_deleted_ids")

user_territory_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="user_territory_history",
    layer_id=Layer.SILVER,
)

user_territory_df = user_territory_entity_manager.entity_reader.read()

dfs_to_union = []

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

if not is_incremental:

    updates = territory2_df.selectExpr(
        "Territory1Id__c AS id",
        "Id as id_new",
        "'main' as territory",
        "date_id",
    ).unionByName(
        territory2_df.selectExpr(
            "ParentTerritory1Id__c AS id",
            "ParentTerritory2Id AS id_new",
            "'parent' as territory",
            "date_id",
        )
    )

    window_spec = W.partitionBy(F.col("id")).orderBy(F.col("territory").asc(), F.col("date_id").desc())

    updates = updates.withColumn("row_num", F.row_number().over(window_spec)).filter(F.col("row_num") == 1).drop("row_num", "date_id", "territory")

    salesterritorysf_df = update_id_column(salesterritorysf_df, updates, "Id")
    salesterritorysf_df = update_id_column(salesterritorysf_df, updates, "ParentTerritoryId")

    territory2_df = update_id_column(territory2_df, updates, "Id")
    territory2_df = update_id_column(territory2_df, updates, "ParentTerritory2Id")    

    salesterritorysf_df = process_entity_df(salesterritorysf_df, salesterritorysf_silver_entity_manager)
    territory2_df = process_entity_df(territory2_df, territory2_silver_entity_manager)
    dfs_to_union = [salesterritorysf_df, territory2_df]

df = process_entity_df(df, silver_entity_manager, dfs_to_union, target)

df = df.join(manually_deleted_ids.filter("entity = 'salesterritory'"), on=["id"], how="left_anti")

# COMMAND ----------

for df_to_union in dfs_to_union:
    df = df.unionByName(df_to_union, allowMissingColumns=True)   

df = set_effective_dates_and_flags(df)

# COMMAND ----------

user_territory_df = user_territory_df.select("territory_id", "country_code").filter(f"country_code in {str(tuple(available_countries))}").distinct()

df = (
    df.alias("df")
    .join(
        user_territory_df.alias("id_country"),
        on=F.col("df.id")==F.col("id_country.territory_id"),
        how="left"
    )
    .join(
        user_territory_df.alias("parent_id_country"),
        F.col("df.parent_territory_id") == F.col("parent_id_country.territory_id"),
        "left"
    )
    .selectExpr(
        "df.*",
        "id_country.country_code as country_id_based",
        # "id_country.sales_territory_id AS sales_territory_id_join_condn",
        "parent_id_country.country_code as country_parent_id_based",
        # "parent_id_country.sales_territory_id as parent_sales_territory_id_join_condn"
    )
)

df = df.withColumn("country_code", 
                        F.when(F.col("name").isin("ES", "PT"),
                        F.col("name")
                   ).when(
                       F.col("country_code").isin("ES", "PT", "US"),
                       F.col("country_code")
                   ).otherwise(
                       F.coalesce(F.col("country_id_based"), F.col("country_parent_id_based"))
                   )) # logic changed here

# COMMAND ----------

parent_territory_ids = df.select("parent_territory_id").distinct()
if is_incremental:
    parent_territory_ids = parent_territory_ids.unionByName(
        target.select("parent_territory_id").distinct()
    ).distinct()

df = (
    (
        df.alias("df").join(
            parent_territory_ids.alias("parent_ids"),
            (F.col("df.id") == F.col("parent_ids.parent_territory_id"))
            & (
                (F.col("df.country_code").isin(available_countries))
                | (F.col("df.name").isin(available_countries))
            ),
            "left",
        )
    )
    .drop("is_parent")
    .selectExpr(
        "df.*",
        f"IF(parent_ids.parent_territory_id is null OR name in {str(tuple(available_countries))}, 0, 1) as is_parent",
    )
    .withColumn(
        "parent_territory_id",
        F.when(F.col("name").isin("ES", "PT"), F.lit(None)).otherwise(
            F.col("parent_territory_id")
        ),
    )
    .filter(
        f"country_code in {str(tuple(available_countries))} OR name in {str(tuple(available_countries))}"
    )
)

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
