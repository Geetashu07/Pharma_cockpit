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

    id_hash_dates_df = df.selectExpr(
        "id",
        "country_code",
        "semantic_hash",
        "CAST(last_modified_date as date) AS last_modified_date",
        "CAST(last_modified_date AS timestamp) AS last_modified_timestamp",
        "date_id",
    ).dropDuplicates()

    window_spec = W.partitionBy("id", "country_code", "last_modified_date").orderBy(
        F.col("last_modified_timestamp").desc()
    )

    id_hash_dates_df = (
        id_hash_dates_df.withColumn("row_num", F.row_number().over(window_spec))
        .filter("row_num = 1")
        .drop("row_num", "last_modified_timestamp")
    )

    window_spec = W.partitionBy("id", "country_code").orderBy("last_modified_date")

    df_sessioned = id_hash_dates_df.withColumn(
        "session_number",
        F.sum(
            F.when(
                F.col("semantic_hash")
                != F.lag(F.col("semantic_hash"), 1).over(window_spec),
                1,
            ).otherwise(0)
        ).over(window_spec),
    )

    semantic_hash_dates = df_sessioned.groupBy(
        "id", "country_code", "semantic_hash", "session_number"
    ).agg(
        F.min("last_modified_date").cast("date").alias("earliest_last_modified_date"),
        F.max("last_modified_date").cast("date").alias("latest_last_modified_date"),
        F.max("date_id").alias("latest_date_id"),
    )

    id_max_end_date_adjusted = (
        semantic_hash_dates.groupBy("id", "country_code")
        .agg(F.max("latest_last_modified_date").alias("latest_last_modified_date"))
        .withColumn("adjusted_end_date", F.lit("9999-12-31").cast("date"))
    )

    semantic_hash_dates = semantic_hash_dates.join(
        id_max_end_date_adjusted,
        on=["id", "country_code", "latest_last_modified_date"],
        how="left",
    ).withColumn(
        "latest_last_modified_date",
        F.coalesce(F.col("adjusted_end_date"), F.col("latest_last_modified_date")),
    )

    # Join back the start_dates with the original dataframe to assign start_date per record
    df = (
        df.alias("df")
        .join(
            semantic_hash_dates.alias("semantic_hash_dates"),
            (
                (
                    F.col("df.semantic_hash")
                    == F.col("semantic_hash_dates.semantic_hash")
                )
                & (F.col("df.date_id") == F.col("semantic_hash_dates.latest_date_id"))
                & (
                    F.col("df.country_code")
                    == F.col("semantic_hash_dates.country_code")
                )
            ),
            how="inner",
        )
        .selectExpr(
            "df.*",
            "semantic_hash_dates.earliest_last_modified_date",
            "semantic_hash_dates.latest_last_modified_date",
        )
    )

    df = (
        df.withColumn(
            "start_date",
            F.coalesce(F.col("start_date"), F.col("earliest_last_modified_date")),
        )
        .withColumn(
            "end_date",
            F.greatest(F.col("end_date"), F.col("latest_last_modified_date")),
        )
        .drop("earliest_last_modified_date", "latest_last_modified_date")
    )

    # set created date for earliest date of a new record
    earliest_start_date = (
        df.filter(~F.col("id_exists_in_history"))
        .groupBy("id", "country_code")
        .agg(F.min("start_date").alias("start_date"))
        .withColumn("is_earliest_start_date", F.lit(True))
    )
    df = (
        df.join(
            earliest_start_date, on=["id", "country_code", "start_date"], how="left"
        )
        .withColumn(
            "start_date",
            F.when(
                F.col("is_earliest_start_date"),
                F.coalesce(F.col("created_date").cast("date"), F.col("start_date")),
            ).otherwise(F.col("start_date")),
        )
        .drop("is_earliest_start_date")
    )

    # Define window to partition data by ID and country, ordered by date_id
    window_spec = W.partitionBy(F.col("id"), F.col("country_code")).orderBy(
        F.col("start_date")
    )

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
            F.coalesce(F.expr("next_start_date - interval 1 day"), F.col("end_date")),
        )
        .withColumn(
            "is_current",
            # Mark record as current if end_date is set to far future
            F.col("end_date") == F.lit("9999-12-31"),
        )
        .drop("next_start_date")  # Drop intermediate columns
    )

    # Identify the latest record for each (id) pair by max(end_date)
    id_max_end_dates = (
        df.groupBy("id", "country_code")
        .agg(F.max("end_date").alias("end_date"))
        .withColumn("is_latest", F.lit(True))
    )  # Mark these records as latest

    # Join back to mark is_latest flag in original dataframe
    df = (
        df.drop("is_latest")
        .join(id_max_end_dates, on=["id", "country_code", "end_date"], how="left")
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

def map_accounts(df, accountmapping_addressduplicates, accountmapping_addressmanualmap):

    df = df.withColumn("ExecAccountId", F.concat_ws("_", F.lit("Veeva"), F.col("country_code"),F.col("id")))

    accounts = df.filter(F.col("is_latest") & F.col("plan_to_account_sap_id").isNotNull()).select(
        "ExecAccountId", "plan_to_account_sap_id"
    )

    accounts_with_status_flag = df.select(
        "ExecAccountId", "plan_to_account_sap_id", "is_latest", "account_status", "country_code", "last_modified_date"
    ).withColumn(
        "is_status_active", 
        F.when(
            (F.col("country_code").isin(["ES", "PT"])) & (F.col("account_status").isin(["Active", "Approved", "Pending Approval", "true"])), F.lit(True)
        ).when(
            (F.col("country_code") == "US") & (F.col("account_status") == 'true'), F.lit(True)
        ).otherwise(F.lit(False))
    )

    window_spec = W.partitionBy("plan_to_account_sap_id").orderBy(
        F.desc("is_status_active"), F.desc("last_modified_date")
    )

    account_latest_sap = (
        accounts_with_status_flag.filter(F.col("is_latest"))
        .withColumn("rn", F.row_number().over(window_spec))
        .filter(F.col("rn") == 1)
        .select("ExecAccountId", "plan_to_account_sap_id")
    )

    sap_corrected_mappings = (
        accounts.alias("account").join(
            account_latest_sap.alias("account_latest_sap"),
            F.col("account.plan_to_account_sap_id") == F.col("account_latest_sap.plan_to_account_sap_id"),
            "left"
        ).selectExpr(
            "account.ExecAccountId AS ExecAccountId",
            "account_latest_sap.ExecAccountId AS MappedAccountId"
        )
    )

    window_spec = W.partitionBy("idB").orderBy(
        F.desc("addressSimilarity"), F.asc("ida")
    )

    accountmapping_addressduplicates = (
        accountmapping_addressduplicates.filter(
            (F.col("addressSimilarity") > 0.98) & (F.col("ida") < F.col("idb"))
        )
        .withColumn("rn", F.row_number().over(window_spec))
        .filter(F.col("rn") == 1)
    )

    window_spec = W.partitionBy("idB").orderBy(F.asc("ida"))

    accountmapping_addressmanualmap = (
        accountmapping_addressmanualmap.filter("match = 1")
        .withColumn("rn", F.row_number().over(window_spec))
        .filter(F.col("rn") == 1)
    )

    #  mapping
    account_id_mapped = (
        accounts.alias("account")
        .join(
            accountmapping_addressmanualmap.alias("accountmapping_addressmanualmap"),
            F.col("account.execAccountId")
            == F.col("accountmapping_addressmanualmap.idb"),
            "left"
        )
        .join(
            sap_corrected_mappings.alias("sap_corrected_mappings"), F.col("account.ExecAccountId") == F.col("sap_corrected_mappings.ExecAccountId"), how="left"
        )
        .join(
            accountmapping_addressduplicates.alias("accountmapping_addressduplicates"),
            F.col("account.execAccountId")
            == F.col("accountmapping_addressduplicates.idb"),
            "left"
        )
        .selectExpr(
            "account.ExecAccountId AS ExecAccountId",
            "COALESCE(accountmapping_addressmanualmap.ida, sap_corrected_mappings.MappedAccountId, accountmapping_addressduplicates.ida) AS MappedAccountId"
        )
    )

    df = df.join(
        account_id_mapped,
        on=["ExecAccountId"],
        how="left"
    )

    df = df.withColumn("mapped_account_id", F.coalesce(F.col("MappedAccountId"), F.col("ExecAccountId"))).drop("MappedAccountId")

    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="account_history",
    layer_id=Layer.SILVER,
)

write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None

df = silver_entity_manager.entity_reader.read_source(incremental=is_incremental)

if df.isEmpty():
    dbutils.notebook.exit("No new records")

target = silver_entity_manager.entity_reader.read()

recordtype_silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.VEEVA,
    entity_id="record_type",
    layer_id=Layer.SILVER,
)
recordtype_df = recordtype_silver_entity_manager.entity_reader.read_source(
    incremental=False
)

catalog = CatalogManager.sales_catalog.name

accountmapping_addressduplicates = spark.table(
    f"{catalog}.sales_pharma_cockpit_gold.accountMapping_addressDuplicates"
)
accountmapping_addressmanualmap = spark.table(
    f"{catalog}.sales_pharma_cockpit_gold.accountMapping_addressManualMap"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = df.filter((~F.col("IsPersonAccount")) & (F.col("Country_Code__c").isNotNull()) & (F.col("Country_Code__c").isin(["ES", "PT", "US"])))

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

if "id_exists_in_history" not in df.columns:
    df = df.withColumn("id_exists_in_history", F.lit(False))

df = set_effective_dates_and_flags(df)

# COMMAND ----------

recordtype_df = recordtype_silver_entity_manager.entity_transformer.rename_columns(
    recordtype_df
)
recordtype_df = recordtype_silver_entity_manager.entity_transformer.dedup(recordtype_df)

df = (
    df.alias("df")
    .join(
        recordtype_df.alias("record_type"),
        F.col("df.record_type_id") == F.col("record_type.id"),
        "left",
    )
    .selectExpr("df.*", "record_type.name as account_type_record_type")
    .withColumn(
        "account_type",
        F.coalesce(F.col("account_type"), F.col("account_type_record_type")),
    )
)

# COMMAND ----------

# map accounts
df = map_accounts(df, accountmapping_addressduplicates, accountmapping_addressmanualmap)

# COMMAND ----------

final_df = silver_entity_manager.entity_transformer.cast_datatype(df)
final_df = silver_entity_manager.entity_transformer.trim(final_df)
final_df = silver_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = silver_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = silver_entity_manager.entity_transformer.apply_defaults(final_df)
final_df = silver_entity_manager.entity_transformer.select_columns(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

silver_entity_manager.entity_writer.write(final_df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
