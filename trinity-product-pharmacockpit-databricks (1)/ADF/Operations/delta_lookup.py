# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("query", "")

query = dbutils.widgets.get("query")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

result = [row.asDict() for row in spark.sql(query).collect()]

# COMMAND ----------

# MAGIC %md
# MAGIC # Exit

# COMMAND ----------

dbutils.notebook.exit(result)
