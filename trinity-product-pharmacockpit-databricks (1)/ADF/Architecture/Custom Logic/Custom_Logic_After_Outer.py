# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ### Automatic script for extracting data based on scripts
# MAGIC
# MAGIC
# MAGIC This script has been created for automatic and standardize way to extract data to third parties
# MAGIC
# MAGIC
# MAGIC repo for scripts: https://dev.azure.com/RBPulse/Pulse%20Data/_git/SalesEx_Scripts?path=/scripts/Export
# MAGIC
# MAGIC repo for configs: https://dev.azure.com/RBPulse/Pulse%20Data/_git/SalesEx_ADFConfigs?path=/ADFConfigs/General/export.csv

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from datetime import datetime

from pyspark.sql.functions import array, col, explode, lit, struct

from ETL.GLOBALS.etl_config import spark
from ETL.SQL.get_script import get_script
from ETL.SQL.prepare_script import prepare_script

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("path", "")  # sql_process_key
dbutils.widgets.text("environment", "dev")

# COMMAND ----------

path = dbutils.widgets.get("path")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

raw_script = get_script(
    f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/scripts/"
    + path
)

format_dict = {"environment": f"trinity_{environment}_domain_sales"}
format_style = "replace"

# Prepare sql script by populating placeholders
script = prepare_script(raw_script, format_dict, format_style)

print(script)

# COMMAND ----------

# MAGIC %md
# MAGIC # Execute SQL scripts

# COMMAND ----------


# Execute sql scripts.
# Replace address issue where some contributors new line notation is different
script = script.replace(";\r\n", ";\n")
script = script.split(";\n")
for s in script:
    print(datetime.now().strftime("%y-%m-%d %H:%M:%S"))
    print(s)
    spark.sql(s)
    print()
