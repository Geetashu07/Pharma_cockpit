# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source", "")
source = dbutils.widgets.get("source")

dbutils.widgets.text("environment", "dev")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Gather config

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE TEMP VIEW last_succesful_read AS
# MAGIC
# MAGIC SELECT Source, `Table`, Destination, LastRead, RowsRead, Status
# MAGIC FROM (
# MAGIC   SELECT *, ROW_NUMBER() OVER (PARTITION BY Destination ORDER BY LastRead DESC) rn
# MAGIC   FROM  trinity_${environment}_domain_sales.sales_pharma_cockpit_config.config_salesforce_read_log
# MAGIC   WHERE Source = '$source' AND Status = 'Succeeded'
# MAGIC     )
# MAGIC   WHERE rn = 1;
# MAGIC
# MAGIC CREATE OR REPLACE TEMP VIEW update_salesforce_config AS
# MAGIC SELECT
# MAGIC   t1.Source,
# MAGIC   t1.Columns,
# MAGIC   t1.Table,
# MAGIC   t1.Destination,
# MAGIC   t1.Filters,
# MAGIC   t1.CountryCol,
# MAGIC   coalesce(t2.LastRead,t1.LastRead,to_timestamp(from_unixtime(0))) as LastRead
# MAGIC FROM trinity_${environment}_domain_sales.sales_pharma_cockpit_config.config_salesforce_staging t1
# MAGIC LEFT JOIN  last_succesful_read t2
# MAGIC ON t1.Source = t2.Source AND t1.Destination = t2.Destination
# MAGIC WHERE t1.source = '$source'

# COMMAND ----------

dups = sql(
    "select Destination d from update_salesforce_config group by Destination having count(1) > 1"
)
if dups.count() != 0:
    raise Exception("Updates contain duplicated Destination tables")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO trinity_${environment}_domain_sales.sales_pharma_cockpit_config.config_salesforce_staging as TRG
# MAGIC USING update_salesforce_config as SRC
# MAGIC ON TRG.Table=SRC.Table AND TRG.Destination=SRC.Destination and TRG.source IN ('$source')
# MAGIC WHEN MATCHED THEN
# MAGIC UPDATE SET
# MAGIC LastRead = SRC.LastRead
