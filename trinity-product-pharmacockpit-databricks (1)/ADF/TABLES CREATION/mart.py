# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.config.env import ENVIRONMENT as env
from pharmacy.utils.utils import set_owner

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

catalog = f"trinity_{env}_domain_sales"

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_CyclePlanTargetFrequency

# COMMAND ----------

qualified_table_name = "sales_pharma_cockpit_gold.mart_CyclePlanTargetFrequency"
create_query = f"""
CREATE TABLE { catalog }.{qualified_table_name} (
    CyclePlanTarget_HashKey STRING,
    CycleId STRING,
    CycleSrcId STRING,
    Country STRING,
    Source STRING,
    SalesTeamName STRING,
    AssType STRING,
    AssCd STRING,
    TargetType STRING,
    TargetValue DECIMAL(20, 3),
    date_id STRING,
    CreatedDate TIMESTAMP,
    LastModifiedDate TIMESTAMP,
    ETLDate TIMESTAMP,
    SourceFile STRING,
    DQ INT,
    DQR ARRAY<STRING>
) USING DELTA
CLUSTER BY (Source, Country)"""

# COMMAND ----------

spark.sql(create_query)
set_owner(f"{catalog}.{qualified_table_name}")
