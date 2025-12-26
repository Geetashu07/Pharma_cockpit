# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC ## Update dictionary
# MAGIC Using the etl framework, this notebook will land metadata for named schemas and persist this snapshot in the dictionary schema.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports
# MAGIC
# MAGIC ### Import python library
# MAGIC Imports the python library attatched as egg to cluster.
# MAGIC
# MAGIC This import statement imports all the classes required to orchestrate etl processes, it also imports the following global variables:
# MAGIC - ROOT_DIR: root directory to source sql scripts from (prepended to sql script file paths), False in dev (where scripts are sourced from repo), some file path in QA and prod.
# MAGIC - API: api object used to retrieve sql scripts, an instantiated api object in dev, False in qa and prod (which causes sql to be picked up using file path alone.)
# MAGIC - ETL_CONFIG: the etl configuration table, eg etl.etl
# MAGIC - LAND_CONFIG: the land configuration table.
# MAGIC - SQL_CONFIG: the sql scripts configuration table.

# COMMAND ----------

import json

import IPython

from AzureAPI.get_api import API, ROOT_DIR
from ETL.CLASS.etl_class import *
from ETL.CLASS.land_class import *
from ETL.CLASS.sql_class import *
from pharmacy.config import Catalog
from pharmacy.config.env import ENVIRONMENT as env

print("Global variables...")
print(f"ROOT_DIR: {ROOT_DIR}")
print(f"API: {API}")
print(f"ETL_CONFIG: {ETL_CONFIG}")
print(f"LAND_CONFIG: {LAND_CONFIG}")
print(f"SQL_CONFIG: {SQL_CONFIG}")

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

SALES_CATALOG = f"{Catalog.sales_catalog.name}"

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets
# MAGIC - partition_dictionary: The partitions of data to land expressed as a dictionary, eg. {'p1': ['mart']}.
# MAGIC - etl_key: An etl_key that corresponds to an etl_key in the etl config table (etl.etl).
# MAGIC - branch: The branch of the devops repository to source sql scripts from (only used in development environment).
# MAGIC
# MAGIC
# MAGIC In the command below these widgets are created, where the widget is a string representing a dict or list the eval function is used to convert to a proper string or list.

# COMMAND ----------

dbutils.widgets.text(
    "partition_dictionary",
    f"{{'p1': ['{SALES_CATALOG}.sales_pharma_cockpit_gold']}}",
)  # provided with getPartitionKeys notebook.
dbutils.widgets.text("etl_key", "update_dictionary")  # sql_process_key
dbutils.widgets.text(
    "branch", "master"
)  # only relevant in dev environment, branch to take scripts from


# convert partition dictionary to real dict (from string)
partition_dictionary = eval(dbutils.widgets.get("partition_dictionary"))
branch = dbutils.widgets.get("branch")
etl_key = dbutils.widgets.get("etl_key")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# MAGIC %md
# MAGIC ## DEVELOPMENT FEATURE - DEFINING GLOBAL VARIABLES

# COMMAND ----------

# if branch is master lib is going to pick scripts from adlsgen2
# if branch != master the scripts are taken from DEVOPS feature branch
if branch == "master":
    ROOT_DIR = f"/Volumes/trinity_{env}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{env}_dd_trinity_{env}_domain_sales_pharma_cockpit_config/"
    API = False

# COMMAND ----------

# MAGIC %md
# MAGIC ### Set devops branch
# MAGIC AzureAPI object is only available in dev environment (otherwise set to False).
# MAGIC
# MAGIC The code below will change the feature branch from the default (master) to the branch shown in the branch widget.

# COMMAND ----------

# if in dev environment pick up scripts with api call to devops repo
if API:
    print(f"API object available. Current branch is {API.branch}")
    if API.branch != branch:
        API.switch_branch(branch)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Instantiate ETL object
# MAGIC
# MAGIC And get configurations corresponding to the etl_key in the etl_key widget

# COMMAND ----------

etl = ETL(etl_config=ETL_CONFIG, land_config=LAND_CONFIG, sql_config=SQL_CONFIG)

# COMMAND ----------

# get configs for specfic etl process
etl.get_etl_config(etl_key)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Land data
# MAGIC For each land_key in the etl process land data.
# MAGIC
# MAGIC Land data takes on optional argument, p_dict, a partition dictionary that is used to select a subset of data from the archived data object.
# MAGIC
# MAGIC Supported land functions:
# MAGIC - spark_read_file: for landing parquet or csv.

# COMMAND ----------

etl.land_data(p_dict=partition_dictionary)

# COMMAND ----------

# MAGIC %md
# MAGIC # Execute sql
# MAGIC For each sql_key, retrieve sql scripts, prepare them for execution and exeute.
# MAGIC
# MAGIC - root and api paramaters are used to determine where the script is collected from.
# MAGIC - sql_dictionary paramater is used to populate sql scripts with values in the sql dictionary
# MAGIC
# MAGIC Supported sql functions:
# MAGIC - simple_sql: collect script, format using replace method, execute.
# MAGIC - scd_sql: collect script, use python to create additional elements of sql_dictionary (specfific to slowly changing dimensions), format using format method, execute.
# MAGIC
# MAGIC Note on sql dictionaries:
# MAGIC - The sql dictionary used to populate scripts can be a combination of multiple sql dictionaries, sql dictionaries can be expressed in the sql config table, in the etl config table or they can be passed in as an argument to the run_sql function call. For a given sql script the sql_dictionary used to prepare the script will be a merge of the three, where there are conflicting values between sql dictionaries the order of precedence is sql config table, etl config table, passed arguments.

# COMMAND ----------

etl.run_sql(
    sql_dictionary={"environment": f"trinity_{env}_domain_sales"},
    root=ROOT_DIR,
    api=API,
)
