# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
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
market_data_csv = market_data.toPandas()

month = datetime.now().strftime("%Y%m")
date = datetime.now().strftime("%Y%m%d")
print(month, date)

outdir = (
    "dbfs:"
    + f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_bronze/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_bronze/closeup/GlobalReckittMarkets/Global_marketdefinition_powerapps/tenant_id=CLOSE_UP/month_id={month}/date_id={date}/"
)
filename = f"Global_marketdefinition_{date}.csv"

dbutils.fs.mkdirs(outdir)
print("Created path: ", outdir)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

market_data_csv.to_csv(outdir.replace("dbfs:", "/") + filename, sep="|", index=False)
