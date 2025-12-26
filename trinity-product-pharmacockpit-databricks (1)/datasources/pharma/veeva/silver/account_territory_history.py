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
dfs_to_union = []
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
        F.greatest(F.col("end_date").cast("date"), F.col("latest_last_modified_date"))
    ).drop("earliest_last_modified_date", "latest_last_modified_date")

    # set created date for earliest date of a new record
    earliest_start_date = (df.filter(~F.col("id_exists_in_history"))
                           .groupBy("id")
                           .agg(F.min("start_date").alias("start_date"))
                           .withColumn("is_earliest_start_date", F.lit(True))
                           )
    df = df.join(
            earliest_start_date, on=["id", "start_date"], how="left"
            ).withColumn(
                "start_date",
                F.when(
                    F.col("is_earliest_start_date"),
                    F.coalesce(F.col("created_date").cast("date"), F.col("start_date"))
                ).otherwise(F.col("start_date"))
            ).drop("is_earliest_start_date")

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
    latest_target = target.filter(F.col("is_latest")).withColumn(
        "id_exists_in_history", F.lit(True)
    )

    # Select distinct keys
    existing_ids = latest_target.select(
        "id", "id_exists_in_history"
    ).distinct()

    # Mark source rows that have matching historical ID as existing in history
    enriched_source = source.join(
        existing_ids, on=["id"], how="left"
    ).withColumn(
        "id_exists_in_history", F.coalesce(F.col("id_exists_in_history"), F.lit(False))
    )

    # Union source + filtered target (latest only)
    return latest_target.unionByName(enriched_source)

# COMMAND ----------

def perform_generic_transformations(df, entity_manager, dedup=True):
    """
    Applies common transformations to an entity DataFrame.
    """
    df = entity_manager.entity_transformer.derive_columns(df)
    df = entity_manager.entity_transformer.rename_columns(df)

    # Ensure all configured columns exist, adding them as null if not
    for config in entity_manager.entity_config.columns:
        if config.name not in df.columns:
            df = df.withColumn(config.name, F.lit(None))
    
    df = entity_manager.entity_transformer.select_columns(df)
    df = entity_manager.entity_transformer.cast_datatype(df)
    df = entity_manager.entity_transformer.trim(df)
    if dedup:
        df = entity_manager.entity_transformer.dedup(df)
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="account_territory_history",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

groupsf_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="groupsf",
    layer_id=Layer.SILVER,
)
groupsf_df = groupsf_silver_entity_manager.entity_reader.read_source(incremental=False)

accountterritorytsf_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="accountterritorytsf",
    layer_id=Layer.SILVER,
)
accountterritorysf_df = accountterritorytsf_silver_entity_manager.entity_reader.read_source(incremental=False)

sales_territory_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="sales_territory_history",
    layer_id=Layer.SILVER,
)
sales_territory_df = sales_territory_silver_entity_manager.entity_reader.read()

if not is_incremental:
    # to update ids
    territory2_silver_entity_manager = EntityManager(
        lakehouse_id=Datasource.VEEVA,
        entity_id="territory2",
        layer_id=Layer.SILVER,
    )
    territory2_df = territory2_silver_entity_manager.entity_reader.read_source(incremental=False)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

min_date_id = df.select(F.min("date_id")).collect()[0][0]

groupsf_df = perform_generic_transformations(groupsf_df, groupsf_silver_entity_manager)
accountterritorysf_df = perform_generic_transformations(accountterritorysf_df.filter(F.col("date_id") >= min_date_id), accountterritorytsf_silver_entity_manager)

sales_territory_df = sales_territory_df.selectExpr("id", "country_code as country", "name as territory_name").filter(F.col("country").isin(available_countries)).distinct()

if not is_incremental:
    territory2_df = territory2_df.selectExpr(
        "Territory1Id__c AS related_id",
        "Id as related_id_new",
        "'main' as territory",
        "date_id",
    ).unionByName(
        territory2_df.selectExpr(
            "ParentTerritory1Id__c AS related_id",
            "ParentTerritory2Id AS related_id_new",
            "'parent' as territory",
            "date_id",
        )
    )

    window_spec = W.partitionBy(F.col("related_id")).orderBy(F.col("territory").asc(), F.col("date_id").desc())

    territory2_df = territory2_df.withColumn("row_num", F.row_number().over(window_spec)).filter(F.col("row_num") == 1).drop("row_num", "date_id", "territory")

    groupsf_df = groupsf_df.join(territory2_df, on=["related_id"], how="left")
    groupsf_df = groupsf_df.withColumn("related_id", F.coalesce(F.col("related_id_new"), F.col("related_id"))).drop("related_id_new")

# COMMAND ----------

df = silver_entity_manager.entity_transformer.derive_columns(df)
df = silver_entity_manager.entity_transformer.rename_columns(df)
df = df.select(*[col.name for col in silver_entity_manager.entity_config.columns if col.name in df.columns])

groupsf_df = (
    groupsf_df.filter("type like '%Territory%'").alias("groupsf_df").join(
        sales_territory_df.alias("sales_territory_df"),
        F.col("sales_territory_df.id") == F.col("groupsf_df.related_id"),
        how="left"
    ).selectExpr(
        "groupsf_df.id AS user_or_group_id",
        "groupsf_df.related_id AS sales_territory_id",
        "groupsf_df.type",
        "groupsf_df.created_date",
        "groupsf_df.created_by_id",
        "sales_territory_df.country",
        "sales_territory_df.territory_name"
    )
)

owner_df = df.filter(F.col("row_cause") == "Owner").selectExpr("account_id", "user_or_group_id as owner_id", "date_id", "last_modified_date").distinct()

df = (
    df.filter("row_cause not in ('Owner', 'Rule') and is_deleted = False").alias("df").join(
        owner_df.alias("owner_df"),
        on=["account_id", "date_id"],
        how="left"
    ).join(
        groupsf_df.alias("groupsf_df").alias("groupsf_df"),
        on=["user_or_group_id"],
        how="inner"
    ).selectExpr(
        "df.semantic_hash",
        "df.id",
        "owner_df.owner_id",
        "df.account_id",
        "sales_territory_id",
        "df.user_or_group_id",
        "groupsf_df.type",
        "groupsf_df.territory_name",
        "df.row_cause",
        "df.is_deleted",
        "df.date_inserted",
        "groupsf_df.country",
        "ARRAY_MAX(ARRAY(df.last_modified_date, owner_df.last_modified_date)) AS last_modified_date",
        "df.last_modified_by_id",
        "groupsf_df.created_date",
        "groupsf_df.created_by_id",
        "df.date_id"
    )
)

df = (
    df.alias("df").join(
        accountterritorysf_df.alias("accountterritorysf_df"),
        (F.col("accountterritorysf_df.account_id") == F.col("df.account_id")) 
        & (F.col("accountterritorysf_df.date_id") == F.col("df.date_id"))
        & (F.col("accountterritorysf_df.territory_name") == F.col("df.territory_name")),
        how="left"
    ).selectExpr(
        "df.*",
        "accountterritorysf_df.rb_target"
    )
)

# COMMAND ----------

for config in silver_entity_manager.entity_config.columns:
    if config.name not in df.columns:
        df = df.withColumn(config.name, F.lit(None))

df = silver_entity_manager.entity_transformer.select_columns(df)
df = silver_entity_manager.entity_transformer.cast_datatype(df)

if is_incremental:
    df = append_previous_semantichash_from_target(
    target, df)

if "id_exists_in_history" not in df.columns:
    df = df.withColumn("id_exists_in_history", F.lit(False))

df = set_effective_dates_and_flags(df)

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)
final_df = silver_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")

# COMMAND ----------


