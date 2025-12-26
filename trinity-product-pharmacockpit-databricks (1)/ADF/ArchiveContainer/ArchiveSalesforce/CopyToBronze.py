# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source_directory", "")
dbutils.widgets.text("target_directory", "")
dbutils.widgets.text("folder", "")

# COMMAND ----------

source = dbutils.widgets.get("source_directory") + "/" + dbutils.widgets.get("folder")
target = dbutils.widgets.get("target_directory") + "/" + dbutils.widgets.get("folder")

# COMMAND ----------

# MAGIC %md
# MAGIC # Copy from Source to Target

# COMMAND ----------

dbutils.fs.cp(source, target, True)
