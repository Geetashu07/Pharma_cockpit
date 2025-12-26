# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("Source", "")
dbutils.widgets.text("Table", "")
dbutils.widgets.text("RowsRead", "")
dbutils.widgets.text("environment", "dev")

# COMMAND ----------

source = dbutils.widgets.get("Source")
table = dbutils.widgets.get("Table")
rowsread = dbutils.widgets.get("RowsRead")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

currentdate = datetime.date.today()

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

query = """INSERT INTO trinity_{}_domain_sales.sales_pharma_cockpit_config.config_dq_count VALUES ('{}','{}','{}','{}')""".format(
    environment, source, table, currentdate, rowsread
)
sql(query)
