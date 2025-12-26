# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ## Getting Started
# MAGIC
# MAGIC **Steps for merging related rep, customer, or product data from the static mapping file into the designated mart table:**
# MAGIC
# MAGIC 1. **Create the Mapping File**
# MAGIC
# MAGIC     Create the **related_mapping.csv** file with the below schema
# MAGIC       - **id | related_id | country | mart_tablename**
# MAGIC         - id: Identifier for the primary entity (e.g., SalesRepId).
# MAGIC         - related_id: Identifier for the related entity (e.g., RelatedSalesRepId).
# MAGIC         - country: Country of the entity.
# MAGIC         - mart_tablename: Target mart table where the mapping should be inserted (e.g., mart_relatedrep).
# MAGIC       - Ensure that values are separated by a pipe (|).
# MAGIC 2. **Upload the Mapping File**
# MAGIC
# MAGIC     Upload related_mapping.csv to the respective Databricks configuration volume based on the environment:
# MAGIC       - [dev](https://adb-4826308381940078.18.azuredatabricks.net/explore/data/volumes/trinity_dev_domain_sales/sales_pharma_cockpit_config/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config?o=4826308381940078&volumePath=%2FVolumes%2Ftrinity_dev_domain_sales%2Fsales_pharma_cockpit_config%2Fev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config%2Fconfig_tables%2F)
# MAGIC       - [prod](https://adb-7361482389838854.14.azuredatabricks.net/explore/data/volumes/trinity_prod_domain_sales/sales_pharma_cockpit_config/ev_trinity_prod_dd_trinity_prod_domain_sales_pharma_cockpit_config?o=7361482389838854&volumePath=%2FVolumes%2Ftrinity_prod_domain_sales%2Fsales_pharma_cockpit_config%2Fev_trinity_prod_dd_trinity_prod_domain_sales_pharma_cockpit_config%2Fconfig_tables%2F)
# MAGIC 3. **Execute the Workflow Job**
# MAGIC
# MAGIC     Execute the [pharma_upload_config dev](https://adb-4826308381940078.18.azuredatabricks.net/jobs/591097572938894?o=4826308381940078) / [pharma_upload_config prod](https://adb-7361482389838854.14.azuredatabricks.net/jobs/518732764556874?o=7361482389838854) workflow job with the following parameter:
# MAGIC
# MAGIC       - tables = **related_mapping**
# MAGIC
# MAGIC 4. **Run the Notebook**
# MAGIC
# MAGIC     Run this notebook, with the following parameter:
# MAGIC       - mart_related_table = Target mart table where the mapping should be inserted (e.g., mart_relatedrep).
# MAGIC
# MAGIC **This will insert all mappings from related_mapping.csv into the specified mart table.**

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from delta.tables import DeltaTable
from pyspark.sql import functions as F
from pyspark.sql.connect.dataframe import DataFrame

from pharmacy.config.env import ENVIRONMENT as env

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

CATALOG_NAME = f"trinity_{env}_domain_sales"
MART_RELATED_TABLES = {
    "mart_relatedrep": "gold_views_salesrep_2",
    "mart_relatedcustomer": "gold_views_account_2",
    "mart_execrelatedproduct": "gold_views_execproduct",
}

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "mart_related_table", "mart_relatedrep", list(MART_RELATED_TABLES.keys())
)
mart_related_table = dbutils.widgets.get("mart_related_table")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

related_mapping_df = spark.table(
    f"{CATALOG_NAME}.sales_pharma_cockpit_config.related_mapping"
).filter(f"mart_tablename = '{mart_related_table}'")

source_df = spark.table(
    f"{CATALOG_NAME}.sales_pharma_cockpit_gold.{MART_RELATED_TABLES[mart_related_table]}"
)
if mart_related_table != "mart_execrelatedproduct":
    source_df = source_df.filter("isCurrent")
id = source_df.columns[0]
src_id = id.replace("Id", "SrcId")

mart_merge_table = f"{CATALOG_NAME}.sales_pharma_cockpit_gold.{mart_related_table}"
cols_order = spark.table(mart_merge_table).columns

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def merge(df: DataFrame) -> None:
    target_table = DeltaTable.forName(spark, mart_merge_table)

    merge_condition = f"target.`{id}` <=> source.`{id}`"
    update_condition = {
        f"target.{col}": f"source.{col}" for col in df.columns if col != id
    }
    print(f"Merging records into table {mart_merge_table}")
    print(f"Using merge condition - {merge_condition}")
    (
        target_table.alias("target")
        .merge(df.alias("source"), merge_condition)
        .whenMatchedUpdate(set=update_condition)
        .whenNotMatchedInsertAll()
        .execute()
    )


# COMMAND ----------

# MAGIC %md
# MAGIC # Transform

# COMMAND ----------

df = (
    related_mapping_df.alias("map")
    .join(
        source_df.alias("org"),
        on=F.col("map.id") == F.col(f"org.{id}"),
        how="left",
    )
    .join(
        source_df.alias("related"),
        on=F.col("map.related_id") == F.col(f"related.{id}"),
        how="left",
    )
    .select(
        F.col("map.id").alias(id),
        F.col(f"org.{src_id}").alias(src_id),
        F.col("map.related_id").alias(f"Related{id}"),
        F.col(f"related.{src_id}").alias(f"Related{src_id}"),
        F.col("map.country").alias("Country"),
        F.col("org.Source"),
        F.concat(
            F.split(F.col("org.Source"), " ")[0],
            F.lit(" to "),
            F.split(F.col("related.Source"), " ")[0],
        ).alias("RelationshipType"),
        F.lit(True).alias("IsManualMap"),
        F.lit(False).alias("IsAutomatedMap"),
        F.lit(1).alias("Active"),
        F.lit(False).alias("Isdeleted"),
        F.col("org.PartitionCode").alias("PartitionCode"),
        F.col("related.PartitionCode").alias("PartitionCodeRelated"),
    )
)

# Manual id renaming
if mart_related_table == "mart_relatedcustomer":
    id = "CustomerId"
    src_id = id.replace("Id", "SrcId")
    df = df.withColumnsRenamed(
        {
            "AccountId": "CustomerId",
            "AccountSrcId": "CustomerSrcId",
            "RelatedAccountId": "RelatedCustomerId",
            "RelatedAccountSrcId": "RelatedCustomerSrcId",
        }
    )
elif mart_related_table == "mart_execrelatedproduct":
    id = "ExecProductId"
    src_id = id.replace("Id", "SrcId")
    df = df.withColumnsRenamed(
        {
            "ExecProductId": "ProductId",
            "ExecProductSrcId": "ProductSrcId",
            "RelatedProductId": "RelatedProductId",
            "RelatedProductSrcId": "RelatedProductSrcId",
        }
    )

# Adding any extra cols which are there in mart_related table
extra_cols = {
    col: F.lit(None).alias(col) for col in cols_order if col not in df.columns
}

if extra_cols:
    df = df.withColumns(extra_cols)

# Ordering columns
df = df.select(*cols_order)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

merge(df)
