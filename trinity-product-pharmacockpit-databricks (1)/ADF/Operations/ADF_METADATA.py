# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json
from datetime import datetime, timedelta
from json import JSONEncoder

import jsonpickle
import pandas as pd
from azure.identity import ClientSecretCredential
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.mgmt.datafactory.models import *
from azure.mgmt.resource import ResourceManagementClient
from delta.tables import *
from pyspark.sql.functions import *
from pyspark.sql.types import StringType, StructField, StructType

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

# subscription Id, resource group name & datafactory name of the ADF
# Default value is set for Prod

dbutils.widgets.text("Subscription_Id", "1c8e6f54-0377-489d-bf28-4fd0060fe722", "")
dbutils.widgets.text(
    "Resource Group Name", "rg-trinity-dev-product-pharma-cockpit-northeurope", ""
)
dbutils.widgets.text(
    "DataFactory Name", "adf-trinity-dev-pharma-cockpit-northeurope", ""
)
dbutils.widgets.text("skip_adf_metadata", "False", "")
dbutils.widgets.text("environment", "dev", "")

# COMMAND ----------

SKIP_TASK = dbutils.widgets.get("skip_adf_metadata")
database_name = "trinity_" + dbutils.widgets.get("environment") + "_domain_sales"
if SKIP_TASK.lower() == "true":
    print("Skipping task...")
    dbutils.notebook.exit("Task Skipped")

# ADF Connection information
subscription_id = dbutils.widgets.get("Subscription_Id")
rg_name = dbutils.widgets.get("Resource Group Name")
df_name = dbutils.widgets.get("DataFactory Name")

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

tenant_id = "95e66ecc-f2c2-464b-84d9-8fda407bc923"
client_id = dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sn-sp-pharma-client-id")
client_secret = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sn-sp-pharma-client-secret"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

credentials = ClientSecretCredential(
    tenant_id=tenant_id, client_id=client_id, client_secret=client_secret
)
adf_client = DataFactoryManagementClient(credentials, subscription_id)

# Upsert into table using RUN ID for pipelines
deltaTable = DeltaTable.forName(
    spark, f"{database_name}.sales_pharma_cockpit_config.etl_adf_monitor"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Gather and insert data to table

# COMMAND ----------

# Filter condition
filter_params = RunFilterParameters(
    last_updated_after=datetime.now() - timedelta(days=1),
    last_updated_before=datetime.now() + timedelta(0),
)

# Request body
pipeline_runs = adf_client.pipeline_runs.query_by_factory(
    resource_group_name=rg_name, factory_name=df_name, filter_parameters=filter_params
)

# Encode JSON formatted Data using jsonpickle
adfJSON = jsonpickle.encode(pipeline_runs, unpicklable=False)

# Writing JSON Encode data into Python String
adfJSONData = json.dumps(adfJSON, indent=4)


# Decode JSON formatted Data using jsonpickle
ADFactJSON = jsonpickle.decode(adfJSONData)

# Let's load it using the load method to check if we can decode it or not.
# Load JSON using loads() method
AzureJSON = json.loads(ADFactJSON)

data = AzureJSON["value"]

# Define dataframe structure

schema_data = StructType(
    [
        StructField("additional_properties", StringType(), True),
        StructField("run_id", StringType(), True),
        StructField("pipeline_name", StringType(), True),
        StructField("parameters", StringType(), True),
        StructField("invoked_by", StringType(), True),
        StructField("last_updated", StringType(), True),
        StructField("run_start", StringType(), True),
        StructField("run_end", StringType(), True),
        StructField("duration_in_ms", StringType(), True),
        StructField("status", StringType(), True),
        StructField("message", StringType(), True),
    ]
)

spark_df = spark.createDataFrame(data, schema=schema_data)

deltaTable.alias("logs").merge(
    spark_df.alias("updates"), "logs.run_id = updates.run_id"
).whenMatchedUpdate(
    set={
        "status": "updates.status",
        "message": "updates.message",
        "run_end": "updates.run_end",
        "duration_in_ms": "updates.duration_in_ms",
    }
).whenNotMatchedInsertAll().execute()

# Pagination to retrieve data if more than one page is there.

while pipeline_runs.continuation_token is not None:
    filter_params = RunFilterParameters(
        last_updated_after=datetime.now() - timedelta(days=1),
        last_updated_before=datetime.now() + timedelta(0),
        continuation_token=pipeline_runs.continuation_token,
    )
    pipeline_runs = adf_client.pipeline_runs.query_by_factory(
        resource_group_name=rg_name,
        factory_name=df_name,
        filter_parameters=filter_params,
    )

    adfJSON = jsonpickle.encode(pipeline_runs, unpicklable=False)
    adfJSONData = json.dumps(adfJSON, indent=4)
    ADFactJSON = jsonpickle.decode(adfJSONData)
    AzureJSON = json.loads(ADFactJSON)
    data = AzureJSON["value"]

    schema_data = StructType(
        [
            StructField("additional_properties", StringType(), True),
            StructField("run_id", StringType(), True),
            StructField("pipeline_name", StringType(), True),
            StructField("parameters", StringType(), True),
            StructField("invoked_by", StringType(), True),
            StructField("last_updated", StringType(), True),
            StructField("run_start", StringType(), True),
            StructField("run_end", StringType(), True),
            StructField("duration_in_ms", StringType(), True),
            StructField("status", StringType(), True),
            StructField("message", StringType(), True),
        ]
    )
    spark_df = spark.createDataFrame(data, schema=schema_data)
    deltaTable = DeltaTable.forName(
        spark, f"{database_name}.sales_pharma_cockpit_config.etl_adf_monitor"
    )
    deltaTable.alias("logs").merge(
        spark_df.alias("updates"), "logs.run_id = updates.run_id"
    ).whenMatchedUpdate(
        set={
            "status": "updates.status",
            "message": "updates.message",
            "run_end": "updates.run_end",
            "duration_in_ms": "updates.duration_in_ms",
        }
    ).whenNotMatchedInsertAll().execute()

print("Data retrieved for 24 hours from ADF. Check table etl_adf_monitor")

# COMMAND ----------

# %sql
# --select run_id,pipeline_name,run_start,run_end,duration_in_ms/60000 as duration_in_min,status,message from etl.adf_monitor limit 50;
