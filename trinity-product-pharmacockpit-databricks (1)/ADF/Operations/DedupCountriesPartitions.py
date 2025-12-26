# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "")  # sql_process_key

# COMMAND ----------

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# deduplicate if necessary
countryTable = (
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_country"
).format(environment=environment)
partitionsTable = (
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_partitions"
).format(environment=environment)

spark.read.table(countryTable).dropDuplicates(["CountryCode"]).createOrReplaceTempView(
    "dedup_country"
)
spark.read.table(partitionsTable).dropDuplicates(
    ["PartitionCode"]
).createOrReplaceTempView("dedup_partitions")

# COMMAND ----------

# MAGIC %md
# MAGIC # Display Duplicates

# COMMAND ----------

# show duplicates in mart.Country
display(
    spark.sql(
        (
            "select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_country as a left semi join (select CountryCode from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_country group by CountryCode having count(*)>1) as b on a.CountryCode = b.CountryCode"
        ).format(environment=environment)
    )
)

# COMMAND ----------

# show duplicates in mart.partitions
display(
    spark.sql(
        (
            "select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_partitions as a left semi join (select PartitionCode from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_partitions group by PartitionCode having count(*)>1) as b on a.PartitionCode = b.PartitionCode"
        ).format(environment=environment)
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

if (
    spark.sql(
        f"select * from {partitionsTable} as a left semi join (select PartitionCode from {partitionsTable} group by PartitionCode having count(*)>1) as b on a.PartitionCode = b.PartitionCode"
    ).count()
    != 0
):
    spark.sql("INSERT OVERWRITE {partitionsTable} SELECT * from dedup_partitions")

if (
    spark.sql(
        f"select * from {countryTable} as a left semi join (select CountryCode from {countryTable} group by CountryCode having count(*)>1) as b on a.CountryCode = b.CountryCode"
    ).count()
    != 0
):
    spark.sql("INSERT OVERWRITE {countryTable} SELECT * from dedup_country")
