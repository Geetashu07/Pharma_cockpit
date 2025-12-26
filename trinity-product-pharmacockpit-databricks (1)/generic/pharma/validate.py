# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime
from functools import reduce
from operator import and_


from pyspark.sql.connect import functions as F
from pyspark.sql.connect.window import Window as W
from pyspark.sql.connect.dataframe import DataFrame
from pyspark.sql.connect.column import Column

from pharma import (
    CountryCode,
    Datasource,
    Usecase,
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

dbutils.widgets.text("1. current_entity_id", "")
dbutils.widgets.text("2. target_entity_id", "")
dbutils.widgets.multiselect(
    "3. datasource", Datasource.NEWSPAGE_PH.value, ["ALL", *Datasource.values()]
)
dbutils.widgets.text("4. ignore_cols", "")

# COMMAND ----------

current_entity_id = dbutils.widgets.get("1. current_entity_id")
target_entity_id = dbutils.widgets.get("2. target_entity_id")
if dbutils.widgets.get("3. datasource") != "ALL":
    datasource = Datasource(dbutils.widgets.get("3. datasource"))
else:
    datasource = False

ignore_cols = list(map(str.strip, dbutils.widgets.get("4. ignore_cols").split(",")))
ignore_cols = [col.lower() for col in ignore_cols if col != ""]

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

if datasource:
    datasource_filter = F.col("Source") == datasource.gold_value
else:
    datasource_filter = F.lit(True)

target_entity_manager = EntityManager(
    lakehouse_id=Usecase.COCKPIT,
    entity_id=target_entity_id,
    layer_id=Layer.GOLD,
)
target_df = target_entity_manager.entity_reader.read(
    filter_expression=datasource_filter
)
primary_keys = list(map(str.lower, target_entity_manager.entity_config.primary_keys))

if not target_df:
    raise ValueError("Target table not found")

current_df = spark.table(
    f"trinity_prod_domain_sales.sales_pharma_cockpit_gold.{current_entity_id}"
).filter(datasource_filter)

current_df_columns = list(map(str.lower, current_df.columns))
target_df_columns = list(map(str.lower, target_df.columns))

# COMMAND ----------

# MAGIC %md
# MAGIC # Validation

# COMMAND ----------

# MAGIC %md
# MAGIC ## Row level validation

# COMMAND ----------

# DBTITLE 1,Review validation results
# 1. PKs extra in current
current_pks_df = current_df.select(*primary_keys)
target_pks_df = target_df.select(*primary_keys)

extra_in_current = current_pks_df.join(target_pks_df, on=primary_keys, how="left_anti")
print(f"Extra PKs in current: {extra_in_current.count()}")
display(extra_in_current)

# 2. PKs extra in target
extra_in_target = target_pks_df.join(current_pks_df, on=primary_keys, how="left_anti")
print(f"Extra PKs in target: {extra_in_target.count()}")
display(extra_in_target)

# 3. For common PKs, check if each common column matches in value across the two dfs
common_columns = [
    col
    for col in current_df_columns
    if col.lower() in map(str.lower, target_df_columns) and col not in primary_keys and col not in ignore_cols
]

print(f"Extra cols in target: {set(target_df_columns) - set(current_df_columns)}")
print(f"Extra cols in current: {set(current_df_columns) - set(target_df_columns)}")

joined_df = (
    current_df.alias("c")
    .join(target_df.alias("t"), on=primary_keys, how="inner")
    .select(
        *primary_keys,
        *[F.col(f"c.{col}").alias(f"current_{col}") for col in common_columns],
        *[F.col(f"t.{col}").alias(f"target_{col}") for col in common_columns],
        *[
            (F.col(f"c.{col}").eqNullSafe(F.col(f"t.{col}"))).alias(f"is_{col}_match")
            for col in common_columns
        ],
    )
    .withColumn(
        "is_row_match",
        reduce(and_, [F.col(f"is_{col}_match") for col in common_columns]),
    )
)

mismatch_df = joined_df.filter(~F.col("is_row_match"))
common_count = joined_df.count()
mismatch_count = mismatch_df.count()
print(
    f"PKs with differences: {mismatch_count} out of total {common_count}. Mismatch ratio: {round(mismatch_count * 100 / common_count, 2)}%"
)
sample_limit = 10
print("Show up to 10 PKs with differences")
diff_rows = mismatch_df.limit(sample_limit).toPandas()

for idx, row in diff_rows.iterrows():
    pk_values = {pk: row[pk] for pk in primary_keys}
    print(f"PK: {pk_values}")
    for col in common_columns:
        if not row[f"is_{col}_match"]:
            print(
                f"  {col}: current = {row[f'current_{col}']}, target = {row[f'target_{col}']}"
            )
    print("-" * 40)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary

# COMMAND ----------

# DBTITLE 1,Source level KPIs
high_level_kpis = {
    "count": F.count("*"),
    "pk_count": F.countDistinct(*primary_keys),
}

# COMMAND ----------

# DBTITLE 1,Source level comparison
# Validate if counts by source match between current and target dataframes
def agg_by_source(df):
    return df.groupby("Source", "Country").agg(
        *[formula.alias(kpi) for kpi, formula in high_level_kpis.items()]
    )


def generate_validation_df(current_df: DataFrame, target_df: DataFrame) -> DataFrame:
    high_level_df = (
        agg_by_source(current_df)
        .alias("c")
        .join(
            agg_by_source(target_df).alias("t"),
            how="full_outer",
            on=["Source", "Country"],
        )
        .select(
            "Source",
            "Country",
            *[
                F.coalesce(F.col(f"c.{col}"), F.lit(0)).alias(f"c_{col}")
                for col in high_level_kpis
            ],
            *[
                F.coalesce(F.col(f"t.{col}"), F.lit(0)).alias(f"t_{col}")
                for col in high_level_kpis
            ],
        )
        .withColumns(
            {
                f"is_{col}_same": F.col(f"c_{col}").eqNullSafe(F.col(f"t_{col}"))
                for col in high_level_kpis
            }
        )
    )

    # Group KPIs for easy review
    return high_level_df.select(
        "Source",
        "Country",
        F.struct(*[F.col(f"c_{kpi}") for kpi in high_level_kpis]).alias("current"),
        F.struct(*[F.col(f"t_{kpi}") for kpi in high_level_kpis]).alias("target"),
        "is_count_same",
        "is_pk_count_same",
    )

    

# COMMAND ----------

# DBTITLE 1,Review validation results
high_level_df = generate_validation_df(current_df=current_df, target_df=target_df)
summary_df = high_level_df.join(
    mismatch_df.groupby(
        F.col("target_source").alias("Source"), F.col("target_country").alias("Country")
    ).agg(
        F.count("*").alias("mismatch_count"),
    ),
    on=["Source", "Country"],
    how="left",
).withColumn(
    "mismatch_perc",
    F.coalesce(
        F.round(F.col("mismatch_count") * 100 / F.col("target.t_count"), 2), F.lit(0)
    ),
)

# COMMAND ----------

summary_df.display()
