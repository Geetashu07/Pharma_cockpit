# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC # About this Notebook
# MAGIC ### FOR PRODUCTION USE ONLY
# MAGIC ### Automatic script for extracting data based on scripts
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

import gzip

import pyspark.sql.functions as F
from pyspark.sql.types import NullType

from ETL.GLOBALS.etl_config import spark
from ETL.SQL.prepare_script import prepare_script

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("country", "")  # provided with getPartitionKeys notebook.
dbutils.widgets.text("key", "")  # sql_process_key
dbutils.widgets.text("path", "")  # sql_process_key
dbutils.widgets.text("name_of_file", "")  # sql_process_key
dbutils.widgets.text("environment", "dev")

# COMMAND ----------

country = dbutils.widgets.get("country")
key = dbutils.widgets.get("key")
path = dbutils.widgets.get("path")
name_of_file = dbutils.widgets.get("name_of_file")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# reading sql script from REPO
with open(
    f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/scripts/"
    + path
) as fr:
    raw_script = fr.read()

format_dict = {"environment": f"trinity_{environment}_domain_sales"}
format_style = "replace"

# saving dataframe to tmp folder
tmp_folder = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_raw/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_raw/export_data/"
end_folder = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_raw/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_raw/stage_prod_export/"

# Prepare sql script by populating placeholders
script = prepare_script(raw_script, format_dict, format_style)
print(script)
results = spark.sql(script)


# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# creating dataframe with data
df2 = results.select(
    [
        F.lit(None).cast("string").alias(i.name)
        if isinstance(i.dataType, NullType)
        else i.name
        for i in results.schema
    ]
)

df2.coalesce(1).write.format("csv").option("sep", "|").mode("overwrite").save(
    tmp_folder + name_of_file + "/", header="true"
)

# COMMAND ----------

# preparing variables for folder names
data_location = tmp_folder + name_of_file
files = dbutils.fs.ls(data_location)
csv_file = [x.path for x in files if x.path.endswith(".csv")][
    0
]  # find exactly needed file

# COMMAND ----------

print(csv_file)

# COMMAND ----------

# preparing variables
csv_file_relative = csv_file.replace("dbfs:", "")
csv_file_relative_gz = data_location.rstrip("/") + ".gz"
# csv_file_relative_gz = csv_file_relative_gz.replace('/tmp','/dbfs/tmp')

# COMMAND ----------

# 2023-01-09
# Previously file was having UNIX ended lines (CR), this script changes it to WINDOWS (CRLF)
# replacement strings
WINDOWS_LINE_ENDING = b"\r\n"
UNIX_LINE_ENDING = b"\n"

# relative or absolute file path, e.g.:
file_path = csv_file_relative

with open(file_path, "rb") as open_file:
    content = open_file.read()

# Windows ➡ Unix
content = content.replace(WINDOWS_LINE_ENDING, UNIX_LINE_ENDING)

# Unix ➡ Windows
content = content.replace(UNIX_LINE_ENDING, WINDOWS_LINE_ENDING)

with open(file_path, "wb") as open_file:
    open_file.write(content)

# COMMAND ----------

# compressing the csv file into gz
with open(csv_file_relative, "rb") as src, gzip.open(csv_file_relative_gz, "wb") as dst:
    dst.writelines(src)

# COMMAND ----------

end_path = end_folder + country + "/" + name_of_file + ".gz"
source = tmp_folder + name_of_file + ".gz"

# COMMAND ----------

# MAGIC %md
# MAGIC # Export

# COMMAND ----------

dbutils.fs.mv(source, end_path)
dbutils.fs.rm(data_location, recurse=True)  # cleaning tmp folder

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC Exporting to TransferOrders on pulse storage account (ITALY)

# COMMAND ----------

# export_TransferOrders=f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_raw/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_raw/stage_prod_export_trinity/TransferOrders/"

# COMMAND ----------

# if name_of_file == 'ITL_DailySales_TransferOrders':
# dbutils.fs.cp(end_path, '/mnt/TransferOrders_Italy02/onedata-platform/landing/JDE/TransferOrders/region=SEU/')
#  dbutils.fs.cp(end_path, export_TransferOrders)
