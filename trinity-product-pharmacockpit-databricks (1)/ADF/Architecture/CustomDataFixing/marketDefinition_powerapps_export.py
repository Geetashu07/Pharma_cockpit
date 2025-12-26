# Databricks notebook source
# MAGIC %md
# MAGIC # About this notebook
# MAGIC
# MAGIC This script pulls data from [mapping].[global_reckitt_markets] table and saves it directly into bronze. The output is saved month and date wise

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "", "")

# COMMAND ----------

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# source custom mappings from power app sql server
server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
)
database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

table_name = "mapping.global_prescribed_reckitt_markets"
username = "powerapps_user"
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

market_data = (
    spark.read.format("com.microsoft.sqlserver.jdbc.spark")
    .option("url", url)
    .option("query", f"SELECT * FROM {table_name}")
    .option("user", username)
    .option("password", password)
    .load()
)


market_data.createOrReplaceTempView("market_view")

# COMMAND ----------

# MAGIC %md
# MAGIC # Get data from bronze table

# COMMAND ----------

view_query = f"""CREATE OR REPLACE TEMP VIEW join_view 
AS
SELECT t1.Country,
       t1.ProductCode,
       t1.SKU,
       t1.Brand,
       t1.ManufacturerInitials,
       t1.ManufacturerName,
       t1.BU,
       t1.Category,
       t1.Segment,
       t1.SubSegment,
       t1.Stage,
       t1.Form,
       t1.SOURCE,
       t1.SubSource,
       t2.MappedTimestamp,
       t2.MappedBy
FROM (SELECT *,
             sha1(
                   concat_ws(lower(Country), lower(SKU), lower(Brand), lower(ManufacturerInitials), lower(ManufacturerName))
                   ) as hashkey
      from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.prescriber_global_reckitt_markets) t1
LEFT JOIN (select *, 
                  sha1(
                        concat_ws(lower(Country), lower(SKU), lower(Brand), lower(ManufacturerInitials), lower(ManufacturerName))
                        ) as hashkey
           from market_view
           where MappedBy is not null
           ) t2  --Doing the join to get mapped by and mapped time for records already mapped
on t1.hashkey = t2.hashkey"""

spark.sql(view_query)

# COMMAND ----------

df = spark.sql("select * from join_view")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

df.write.format("jdbc").mode("overwrite").option("url", url).option(
    "dbtable", table_name
).option("user", username).option("password", password).option(
    "driver", "com.microsoft.sqlserver.jdbc.SQLServerDriver"
).save()
