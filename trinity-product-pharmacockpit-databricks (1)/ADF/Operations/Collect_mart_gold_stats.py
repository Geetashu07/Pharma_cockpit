# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ## Stats collection
# MAGIC This notebook will collect stats on tables in mart and delta. Data is persisted in dataQuality schema, the tables martStart and goldStats.
# MAGIC
# MAGIC ### Mart stats
# MAGIC - Collected for every delta table (not views) with a DQ column and source/country columns.
# MAGIC - Results returned for every source/country combination.
# MAGIC - Record count.
# MAGIC - DQ record counts: passed records, failed records, untested records.
# MAGIC - Max ETL date (last time table recieved data).
# MAGIC
# MAGIC ### Gold stats
# MAGIC - Collected for every gold table with source and country column.
# MAGIC - Record count.
# MAGIC - Max ETL date (last time table recieved data).

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "")  # sql_process_key

# COMMAND ----------

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Collect and Write Gold Stats

# COMMAND ----------

df = spark.sql(
    (
        f"""
                  SELECT t1.TableName 
                  FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.dictionary_column t1
                  JOIN trinity_{environment}_domain_sales.sales_pharma_cockpit_config.dictionary_table t2
                  ON t1.tableid = t2.tableid
                  WHERE t1.columnName = 'DQ'  
                  AND t1.schemaName = 'mart'
                  AND t2.tableFormat = 'delta'
                  AND t2.isDeleted = False
                  order by 1
                  """
    ).format(environment=environment)
).collect()

table_list = [i.TableName for i in df]

# COMMAND ----------

for table in table_list:
    try:
        spark.sql(
            (
                f"""
    INSERT INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_config.dataQuality_martStats
    SELECT
      '{table}' AS tableName,
      CONCAT_WS(' ',source, country) AS sourceCountry,
      source,
      country,
      count('1') AS recordCount,
      SUM(
        CASE
          WHEN dq = 1 THEN 1
          ELSE 0
        END
      ) AS passedRecordCount,
      SUM(
        CASE
          WHEN dq = 0 THEN 1
          ELSE 0
        END
      ) AS blockedrecordCount,
       SUM(
        CASE
          WHEN dq IS NULL THEN 1
          ELSE 0
        END
      ) AS untestedRecordCount,
      MAX(ETLDate) AS ETLDate,
      CURRENT_TIMESTAMP() AS testTime
    FROM
      mart.{table}
    GROUP by
      source,
      country
    """
            ).format(environment=environment)
        )
        print(table, "...\t Done.")
    except:
        print(table, "...\t FAILED.")

# COMMAND ----------

df = spark.sql(
    (
        f"""
                  --all mart tables with DQ columns that are not views
                  SELECT TableName 
                  FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.dictionary_table
                  WHERE schemaName = 'trinity_{environment}_domain_sales.sales_pharma_cockpit_gold' 
                  AND tableFormat = 'delta'
                  AND TableName like 'gold%'
                  AND isDeleted = False
                  order by 1
                  """
    ).format(environment=environment)
).collect()

table_list = [i.TableName for i in df]

# COMMAND ----------

for table in table_list:
    try:
        spark.sql(
            (
                f"""
    INSERT INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_config.dataQuality_goldStats
    SELECT
      '{table}' AS tableName,
      CONCAT_WS(' ',source, country) AS sourceCountry,
      source,
      country,
      partitionCode,
      count('1') AS recordCount,
      MAX(ETLDate) AS ETLDate,
      CURRENT_TIMESTAMP() AS testTime
    FROM
      trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{table} 
    GROUP by
      source,
      country,
      partitionCode
    """
            ).format(environment=environment, table=table)
        )
        print(table, "...\t Done.")
    except:
        print(table, "...\t FAILED.")
