# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC ### Archive data
# MAGIC
# MAGIC This script is used to transfer files from one file location to another.
# MAGIC
# MAGIC The script will move files in the source directory to the target directory. Subfolders will be created in the target directory that show the month and date data is transferreed, eg 'month_id=202105/date_id=20210512'.
# MAGIC
# MAGIC Transfer will work as follows; folder heirarchy in source will be ignored, all files will be transferred to a single target folder with subdirectores to indicate archive month and date.

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source_directory", "")
dbutils.widgets.text("target_directory", "")

# COMMAND ----------

source_directory = dbutils.widgets.get("source_directory")
target_directory = dbutils.widgets.get("target_directory")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

# MAGIC %run "/NotebooksCommonArchive/AzureDataFactory/ArchiveContainer/archive_functions"

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

logs = move_to_archive(source_directory, target_directory)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

log_string = [str(log) for log in logs]
log_string = ", ".join(log_string)
log_string = log_string.replace("[", "(").replace("]", ")")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

if log_string != "":
    spark.sql(f"INSERT INTO config.container_move_log VALUES {log_string}")
