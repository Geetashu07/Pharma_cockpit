# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC ### Introduction
# MAGIC This notebook returns a list of items/scripts locations for the given branch from the Azure DevOps repository that may be not in use. To evaluate the usage of the scripts, the notebook performs following checks:
# MAGIC - Read all the scripts locations for the given branch and compare it with 'sql_file_path' attribute from the etl.sqlprocess table. Assumption -> locations from DevOps not included in the etl.sqlprocess table are to delete
# MAGIC - Compare etl_plan attribute data from etl.etl table with sql_key from etl.sqlprocess. Assumption -> sql_keys not included in any etl_plan are to delete from DevOps
# MAGIC
# MAGIC E-mail notification is sent when an unused location is detected.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json

import requests
from pyspark.sql.functions import element_at, explode, expr, regexp_replace, split, trim
from pyspark.sql.types import StringType

from pharmacy.config.constants import (
    AZURE_DEVOPS_CONFIG_REPO_ITEMS_ENDPOINT as repo_endpoint,
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets
# MAGIC - branch - the name of the branch you want to check for unused scripts
# MAGIC - repoRootFolder - root folder from the repo you want to check; neccessary for the REST API request
# MAGIC - pipelineName - name of the pipeline that executes the notebook; the information is sent in the e-mail
# MAGIC - dataFactoryName - name of the Data Factory instance; the information is sent in the e-mail
# MAGIC - recipients - list of the e-mail recipients

# COMMAND ----------

dbutils.widgets.text("branch", "master")
dbutils.widgets.text("repoRootFolder", "/scripts")
dbutils.widgets.text("pipelineName", "pipelineName")
dbutils.widgets.text("dataFactoryName", "dataFactoryName")
dbutils.widgets.text("recipients", "")
dbutils.widgets.text("environment", "dev")

var_branch = dbutils.widgets.get("branch")
var_repoRootFolder = dbutils.widgets.get("repoRootFolder")
var_pipelineName = dbutils.widgets.get("pipelineName")
var_dataFactoryName = dbutils.widgets.get("dataFactoryName")
var_recipients = dbutils.widgets.get("recipients")
environment = dbutils.widgets.get("environment")
# dbutils.widgets.remove("p_branch")

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

DEVOPS_CREDENTIALS = {
    "username": "srv.trinity.nongxp@reckitt.com",
    "token": dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sn-srv-ado-pat-token"),
    "repository": repo_endpoint,
}

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


# Function parses the etl.etl_plan attribute. It creates a temp view "v_etl" that consists etl_key and etl_plan in a usable format. As parameter you can provide etl_key string
# Example: explode_etl_plan("ANZB2B_Full")
def explode_etl_plan(etl_key=None):
    condition = ""

    if etl_key == None:
        condition = "1==1"
    else:
        condition = "etl_key == " + '"' + etl_key + '"'

    query = f"SELECT etl_key, etl_plan FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_etl WHERE {condition}"

    etl_df = spark.sql(query)
    etl_df = etl_df.withColumn(
        "etl_plan",
        regexp_replace(
            regexp_replace(regexp_replace("etl_plan", "'", ""), "\\[", ""), "\\]", ""
        ),
    )
    etl_df = etl_df.withColumn(
        "etl_plan",
        regexp_replace(
            regexp_replace(regexp_replace("etl_plan", "\n", ""), "\t", ""), "\r", ""
        ),
    )
    etl_df = etl_df.withColumn("etl_plan", explode(split("etl_plan", ",")))
    etl_df = etl_df.withColumn("etl_plan", trim(etl_df.etl_plan))
    etl_df.createOrReplaceTempView("v_etl")


#   print("SELECT * FROM v_etl")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

exceptions_file = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/config/DevOps_Cleanup_Exceptions.csv"
logic_app_post_url = "https://prod-233.westeurope.logic.azure.com:443/workflows/d7806b7cb21942f7963659db05480bc0/triggers/manual/paths/invoke?api-version=2016-10-01&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=NcKoj2J6bV2RDwa6QGrbttaGUTHjjMDUxe3nkb50YGY"

# COMMAND ----------

# MAGIC %md
# MAGIC ### View of objects to delete creation

# COMMAND ----------

# MAGIC %md
# MAGIC #### Request: get items from DevOps

# COMMAND ----------

# Preparation of parameters for the request.
# Microsoft Documentation: https://docs.microsoft.com/en-us/rest/api/azure/devops/git/items/list?view=azure-devops-rest-6.0#gitversionoptions
PARAMS_ITEMS = {
    #'api-version':'6.0',
    "versionDescriptor.version": var_branch,
    "versionDescriptor.versionType": "branch",
    "scopePath": var_repoRootFolder,
    "recursionLevel": "Full",
    "includeLinks": "True",
}

auth = (DEVOPS_CREDENTIALS["username"], DEVOPS_CREDENTIALS["token"])

# url for getting repository reference
items_url = DEVOPS_CREDENTIALS["repository"]  # +'items?'
# the request
response = requests.get(items_url, auth=auth, params=PARAMS_ITEMS)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# read the response from REST API, choose the proper array of objects ('value') and collect 'path' values on the list on the given condition gitObjectType != 'tree' (most or maybe even every gitObjectType is 'blob')
items_response = response.text
print(items_response)
items_json = json.loads(items_response)
items_json = items_json["value"]

scripts_list = [
    item["objectId"] + "::" + item["path"]
    for item in items_json
    if item["gitObjectType"] != "tree"
]

# COMMAND ----------

# create a temp view for devops items
scripts_df = spark.createDataFrame(scripts_list, StringType())
scripts_df = (
    scripts_df.withColumn("devops_object_id", split("value", "::").getItem(0))
    .withColumn("devops_script_location", split("value", "::").getItem(1))
    .withColumn("devops_subfolder", split("value", "/").getItem(2))
    .withColumn("devops_script_name", element_at(split("value", "/"), -1))
    .drop("value")
)

scripts_df = scripts_df.withColumn(
    "devops_script_location",
    expr("RTRIM(SUBSTRING(devops_script_location, 2, LENGTH(devops_script_location)))"),
)
scripts_df.createOrReplaceTempView("v_devops")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- UNCOMMENT TO SEE THE COMPLETE LIST OF DEVOPS ITEMS LOCATIONS
# MAGIC  --SELECT * FROM v_devops

# COMMAND ----------

# MAGIC %md
# MAGIC #### Check no_1

# COMMAND ----------

# perform check no. 1: devops vs etl.sqlprocess
query = f"""
    SELECT DISTINCT
      v.devops_script_location,
      v.devops_subfolder,
      v.devops_script_name
    FROM v_devops v
    LEFT JOIN trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_sqlprocess s ON s.sql_file_path = v.devops_script_location
    WHERE s.sql_file_path IS NULL
    ORDER BY 2"""

check_no_1_df = spark.sql(query)
check_no_1_df.createOrReplaceTempView("v_check_no_1")

# COMMAND ----------

explode_etl_plan()

# COMMAND ----------

# MAGIC %md
# MAGIC #### Check no_2

# COMMAND ----------

# additional check for sql_file_paths, that are used by different etl_plans
query = f"""
    SELECT DISTINCT mu.sql_file_path, v_etl.etl_key, v_etl.etl_plan
FROM
  (SELECT sql_file_path, count(1)
  FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_sqlprocess
  WHERE sql_file_path IS NOT NULL
  GROUP BY sql_file_path
  HAVING COUNT(1) > 1) mu
INNER JOIN trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_sqlprocess sp ON mu.sql_file_path = sp.sql_file_path
INNER JOIN v_etl ON UPPER(sp.sql_key) = UPPER(v_etl.etl_plan)"""

check_no_pre_2_df = spark.sql(query)
check_no_pre_2_df.createOrReplaceTempView("v_watch_out_for_reuse_of_sql_paths")

# COMMAND ----------

# perform check no. 2: sqlprocess vs etl_plan
query = f"""
    SELECT DISTINCT
      s.sql_file_path,
      s.sql_key
    FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_sqlprocess s
    LEFT JOIN v_etl ON UPPER(s.sql_key) = UPPER(v_etl.etl_plan)
    LEFT JOIN v_watch_out_for_reuse_of_sql_paths wo ON s.sql_file_path = wo.sql_file_path
    WHERE v_etl.etl_key IS NULL AND wo.sql_file_path IS NULL
    ORDER BY 1"""

check_no_2_df = spark.sql(query)
check_no_2_df = check_no_2_df.withColumn(
    "sql_subfolder", split("sql_file_path", "/").getItem(2)
).withColumn("sql_script_name", element_at(split("sql_file_path", "/"), -1))

check_no_2_df.createOrReplaceTempView("v_check_no_2")

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMPORARY VIEW v_complete_list AS
# MAGIC WITH config_to_del AS (
# MAGIC   SELECT
# MAGIC     *
# MAGIC   FROM
# MAGIC     v_check_no_2 etl
# MAGIC       LEFT JOIN v_devops devops
# MAGIC         ON devops.devops_script_location = etl.sql_file_path
# MAGIC   WHERE
# MAGIC     devops.devops_script_location IS NULL
# MAGIC )
# MAGIC SELECT
# MAGIC   devops_script_location AS script_location,
# MAGIC   devops_subfolder AS subfolder,
# MAGIC   devops_script_name AS script_name,
# MAGIC   'devops' AS check_desc
# MAGIC FROM
# MAGIC   v_check_no_1
# MAGIC UNION
# MAGIC SELECT
# MAGIC   sql_file_path,
# MAGIC   sql_subfolder,
# MAGIC   sql_script_name,
# MAGIC   'etl' AS check_desc
# MAGIC FROM
# MAGIC   v_check_no_2
# MAGIC WHERE
# MAGIC   sql_file_path NOT IN (
# MAGIC     SELECT
# MAGIC       sql_file_path
# MAGIC     FROM
# MAGIC       config_to_del
# MAGIC   )
# MAGIC ORDER BY
# MAGIC   1

# COMMAND ----------

# MAGIC %md
# MAGIC #### Load exceptions file

# COMMAND ----------

exceptions_df = (
    spark.read.options(header="True", inferSchema="True", delimiter=",")
    .csv(exceptions_file)
    .createOrReplaceTempView("v_exceptions")
)

# COMMAND ----------

# MAGIC %md
# MAGIC #### v_final_list_to_delete view

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMPORARY VIEW v_final_list_to_delete AS
# MAGIC SELECT
# MAGIC   c.script_location,
# MAGIC   c.subfolder,
# MAGIC   c.script_name
# MAGIC FROM
# MAGIC   v_complete_list c
# MAGIC     LEFT JOIN v_exceptions e
# MAGIC       ON c.script_location = e.script_location
# MAGIC       AND e.exclude_subfolder = 0
# MAGIC     LEFT JOIN v_exceptions e1
# MAGIC       ON c.subfolder = e1.subfolder
# MAGIC       AND e1.exclude_subfolder = 1
# MAGIC WHERE
# MAGIC   e.script_location IS NULL
# MAGIC   AND e1.subfolder IS NULL

# COMMAND ----------

# MAGIC %md
# MAGIC # E-mail preparation and sending

# COMMAND ----------

paths_df = spark.sql("select script_location from v_final_list_to_delete")
paths_list = paths_df.select("script_location").sort("script_location").collect()
paths_list_len = len(paths_list)

# COMMAND ----------

body_string = ""
if paths_list_len == 0:
    dbutils.notebook.exit(0)
else:
    for path in range(len(paths_list)):
        body_string += "- " + paths_list[path].script_location + "<br>"

# COMMAND ----------

# https://stackoverflow.com/questions/68431877/sending-dynamic-file-path-from-azure-databricks-code-to-azure-logic-apps-for-ema
email_to = var_recipients
email_subject = "SalesEx_Scripts maintenance info: unused scripts"
email_body = (
    "Please check the list of unused scripts and remove if you do not need them."
    + "<br>If they are still in use, please add the location of the scripts to the {} file to ignore them during the next check.<br><br>Branch: {}<br>{}".format(
        exceptions_file, var_branch, body_string
    )
    + "<br>Remember to keep etl.plan and etl.sqlprocess config tables up to date! Thank you."
    + "<br><br><b>This e-mail was automatically generated from: </b>{}, {} pipeline".format(
        var_dataFactoryName, var_pipelineName
    )
)

task = {"message": email_body, "title": email_subject, "email_list": email_to}
resp = requests.post(logic_app_post_url, json=task)
# print(resp.status_code)
