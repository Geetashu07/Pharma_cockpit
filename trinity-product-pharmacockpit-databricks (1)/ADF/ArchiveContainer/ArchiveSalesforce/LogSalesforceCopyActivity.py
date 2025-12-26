# Databricks notebook source
# MAGIC %md
# MAGIC # About this notebook
# MAGIC ### Log copy activity
# MAGIC Insert into log table the results of salesforce copy activity

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("Source", "")
dbutils.widgets.text("Table", "")
dbutils.widgets.text("Destination", "")
dbutils.widgets.text("LastRead", "")
dbutils.widgets.text("RowsRead", "")
dbutils.widgets.text("Status", "")
dbutils.widgets.text("environment", "dev")

# COMMAND ----------

source = dbutils.widgets.get("Source")
table = dbutils.widgets.get("Table")
destination = dbutils.widgets.get("Destination")
lastread = dbutils.widgets.get("LastRead")
rowsread = dbutils.widgets.get("RowsRead")
status = dbutils.widgets.get("Status")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

query = f"""INSERT INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_config.config_salesforce_read_log  
            VALUES (
            '{source}',
            '{table}',
            '{destination}',
            '{lastread}',
            '{rowsread}',
            '{status}')"""
print(query)
sql(query)
