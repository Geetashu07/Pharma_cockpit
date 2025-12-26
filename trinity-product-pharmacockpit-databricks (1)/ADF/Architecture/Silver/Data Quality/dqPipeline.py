# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json
from ast import literal_eval

from AzureAPI.azure_api import AzureAPI
from DQ.run_tests import *
from pharmacy.config.config import Catalog
from pharmacy.config.constants import (
    AZURE_DEVOPS_CONFIG_REPO_ITEMS_ENDPOINT as repo_endpoint,
)
from pharmacy.config.env import ENVIRONMENT as environment

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("countryList", "")  # ('US')
dbutils.widgets.text("periodDays", "")  # 3
dbutils.widgets.text("schemaName", "")  # mart
dbutils.widgets.text("tableName", "")  # call
dbutils.widgets.text("source", "")  # ('Veeva_THAI')
dbutils.widgets.text("branch", "")  # ('Veeva_THAI')

countryList = dbutils.widgets.get("countryList")
periodDays = dbutils.widgets.get("periodDays")
schemaName = dbutils.widgets.get("schemaName")
tableName = dbutils.widgets.get("tableName")
source = dbutils.widgets.get("source")
branch = dbutils.widgets.get("branch")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def leval(string):
    try:
        return literal_eval(string)
    except:
        return string


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

trinityCatalogName = Catalog.sales_catalog.name
trinitySchemaName = f"sales_pharma_cockpit_gold"
trinityTableName = f"{schemaName}_{tableName}"

# ETLDate is a mandatory column for all table
where = []
columnList = [
    i.col_name.lower()
    for i in spark.sql(
        f"show columns from {trinityCatalogName}.{trinitySchemaName}.{trinityTableName}"
    ).collect()
]
if leval(countryList) and "country" in columnList:
    where += ["country in {}".format(countryList)]
if leval(periodDays):
    where += ["ETLDate > DATE_ADD(CURRENT_TIMESTAMP(), -{})".format(periodDays)]
if leval(source) and "source" in columnList:
    source_c = str(
        tuple([i.strip() for i in leval(source).strip("(").strip(")").split(",")])
    ).replace(",)", ")")

    where += ["source in {}".format(source_c)]

print("where: {}".format(where))

# check if any data is returned when applying where clause
# if not exit notebook
if where != []:
    w_c = " AND ".join(where)
    count = spark.sql(
        f"SELECT * FROM {trinityCatalogName}.{trinitySchemaName}.{trinityTableName} WHERE {w_c}"
    ).count()
    if count == 0:
        dbutils.notebook.exit("No data to test")

# COMMAND ----------

# # determine which environment notebook is in
# context = json.loads(dbutils.notebook.entry_point.getDbutils().notebook().getContext().toJson())
# #get worskpace id for current environment
# workspace_id = context['tags']['orgId']
# #check if it the same as the dev env workspace id
# dev = '1624928360984409'
# is_dev = dev == workspace_id

if environment == "dev":
    # instantiate API to retrieve sql scripts, set root to false
    DEVOPS_CREDENTIALS = {
        "username": "srv.trinity.nongxp@reckitt.com",
        "token": dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sn-srv-ado-pat-token"),
        "repository": repo_endpoint,
    }
    API = AzureAPI(
        DEVOPS_CREDENTIALS["username"],
        DEVOPS_CREDENTIALS["token"],
        DEVOPS_CREDENTIALS["repository"],
    )
    ROOT_DIR = False
    print("This is development environment...")
    print("API object created.")

else:
    # collect sql scripts from blob, api is false, root_dir is mount path to root blob
    API = False
    ROOT_DIR = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/"
    print("This is not a development environment...")
    print("API is False.")

print("Global variables created...")
print(f"- ROOT_DIR: {ROOT_DIR}")
print(f"- API: {API}")

# COMMAND ----------

# if branch is master lib is going to pick scripts from adlsgen2
# if branch != master the scripts are taken from DEVOPS feature branch
if branch == "master":
    ROOT_DIR = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/"
    API = False
else:
    # reset ROOT_DIR and API values
    from DQ.run_tests import *

    ROOT_DIR = ""
    API.switch_branch(branch)

# COMMAND ----------

# Instantiate with configuration tables
test = TestDQ("dq/config.txt", API, ROOT_DIR)

# COMMAND ----------

# MAGIC %md
# MAGIC # Fit to table

# COMMAND ----------

# filters and prepares configs for populating test pipeline
# test.fit_table(schemaName, tableName)
test.fit_table(trinitySchemaName, trinityTableName)
# populates test pipeline
test.fit_all_tests(where)

# COMMAND ----------

# MAGIC %md
# MAGIC # Run Tests

# COMMAND ----------

# run all tests
test.run_tests()
