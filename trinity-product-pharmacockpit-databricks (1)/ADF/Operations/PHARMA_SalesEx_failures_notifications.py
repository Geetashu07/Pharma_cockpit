# Databricks notebook source
# MAGIC %md
# MAGIC ### Intro
# MAGIC The purpose of this functionality is to inform business users about SalesEx data processing failures. As for now, only BronzeToSilver executions are monitored.
# MAGIC This notebook reads ADF executions logs from etl.adf_monitor table for last 24 hours and for listed sources. If the last execution for a specific country - source combination is failed, a notification to business users is being sent.
# MAGIC Business users' e-mail adresses are taken from rbsalesexesql01.database.windows.net, rbsalesexecprodpowerapps01 database. The table from sql server contains RLS (Row Level Security) data for Pharmacy Cockpit purposes. Having this data, it is possible to build 'send to' list accordingly to the failed sources. For example, if Cegedim 46 File failed for GB, we send an e-mail to the users that have access to GB data in Pharmacy Cockpit + to the users, that are defined as ADMIN or GLOBAL in RLS sql server table.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import requests
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

logic_app_post_url = "https://prod-33.northeurope.logic.azure.com:443/workflows/9fd9e9676d9446abb3b24b818a8bdabc/triggers/When_a_HTTP_request_is_received/paths/invoke?api-version=2016-10-01&sp=%2Ftriggers%2FWhen_a_HTTP_request_is_received%2Frun&sv=1.0&sig=Vj64SazLFoTbnvSJ_MixtEGy61e0p_u4eWYpXFHThg4"

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

dbutils.widgets.text("environment", "dev")
environment = dbutils.widgets.get("environment")

if environment == "dev":
    logic_app_post_url = "https://prod-00.northeurope.logic.azure.com:443/workflows/b372deca79c442108810f27b484ad5f8/triggers/When_a_HTTP_request_is_received/paths/invoke?api-version=2016-10-01&sp=%2Ftriggers%2FWhen_a_HTTP_request_is_received%2Frun&sv=1.0&sig=AtzRYAuda41a2n4eUj-ZyxTHR5oGRHMD_c2ZREyVYpM"


# COMMAND ----------

# MAGIC %md
# MAGIC ### Read ADF logs

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE
# MAGIC OR REPLACE TEMPORARY VIEW view_adf_monitor_24h AS
# MAGIC SELECT
# MAGIC   adf.run_start,
# MAGIC   adf.status,
# MAGIC   adf.source,
# MAGIC   adf.countries,
# MAGIC   row_number() OVER (
# MAGIC     PARTITION BY (source, countries)
# MAGIC     ORDER BY
# MAGIC       (run_start) DESC
# MAGIC   ) rn
# MAGIC FROM
# MAGIC   (
# MAGIC     SELECT
# MAGIC       run_start,
# MAGIC       status,
# MAGIC       regexp_extract(parameters, 'source=([ _A-Za-z0-9]+)') AS source,
# MAGIC       replace(
# MAGIC         replace(
# MAGIC           replace(
# MAGIC             regexp_extract(parameters, 'countries=\([^)]*\)'),
# MAGIC             '(',
# MAGIC             ''
# MAGIC           ),
# MAGIC           "'",
# MAGIC           ""
# MAGIC         ),
# MAGIC         ' ',
# MAGIC         ''
# MAGIC       ) AS countries
# MAGIC     FROM
# MAGIC       trinity_${environment}_domain_sales.sales_pharma_cockpit_config.etl_adf_monitor
# MAGIC     WHERE
# MAGIC       pipeline_name = 'BronzeToSilver'
# MAGIC       AND datediff(minute, run_start, current_timestamp()) <= 1440
# MAGIC       AND regexp_extract(parameters, 'source=([ _A-Za-z0-9]+)') IN (
# MAGIC         'Newspage_HC',
# MAGIC         'Cegedim 46 File',
# MAGIC         'Universal',
# MAGIC         'Newspage_PH'
# MAGIC       )
# MAGIC   ) AS adf

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# MAGIC %md
# MAGIC ### Search if exists an execution with 'Failed' status, that is the last one for a specific country-source combination

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE
# MAGIC OR REPLACE TEMPORARY VIEW view_failed_sources AS
# MAGIC SELECT
# MAGIC   explode(split(countries, ',')) AS country,
# MAGIC   source
# MAGIC FROM
# MAGIC   view_adf_monitor_24h
# MAGIC WHERE
# MAGIC   rn = 1
# MAGIC   AND status = 'Failed'

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE
# MAGIC OR REPLACE TEMPORARY VIEW view_failed_sources_res AS
# MAGIC SELECT
# MAGIC   *,
# MAGIC   concat_ws('_', country, source) as concat_combo
# MAGIC FROM
# MAGIC   view_failed_sources
# MAGIC WHERE concat_ws('_', country, source) NOT IN ('RU_Cegedim 46 File', 'BE_Cegedim 46 File', 'IT_Cegedim 46 File', 'KR_Cegedim 46 File', 'GR_Cegedim 46 File', 'FR_Universal', 'FR_Newspage_PH', 'LV_Cegedim 46 File', 'LT_Cegedim 46 File', 'EE_Cegedim 46 File', 'HU_Cegedim 46 File', 'AT_Cegedim 46 File', 'CH_Cegedim 46 File', 'DE_Cegedim 46 File', 'EG_Cegedim 46 File', 'OM_Cegedim 46 File', 'QA_Cegedim 46 File', 'BH_Cegedim 46 File', 'KW_Cegedim 46 File', 'SA_Cegedim 46 File', 'AE_Cegedim 46 File', 'JO_Cegedim 46 File', 'LB_Cegedim 46 File', 'GB_Cegedim 46 File', 'PL_Cegedim 46 File', 'NZ_Cegedim 46 File', 'AU_Cegedim 46 File', 'CZ_Cegedim 46 File', 'SK_Cegedim 46 File') -- list of excluded country-source combination from notifications

# COMMAND ----------

# MAGIC %md
# MAGIC ### Build a dataframe for failed sources. If there are no records, exit the notebook

# COMMAND ----------

df_failed_sources = spark.sql("SELECT source, country FROM view_failed_sources_res")

# COMMAND ----------

if df_failed_sources.count() == 0:
    dbutils.notebook.exit("No failed sources detected.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Transform country and source data to use it in the e-mail in a convenient way

# COMMAND ----------

df_failed_sources_combined = df_failed_sources.groupby("source").agg(
    F.concat_ws(", ", F.collect_list(df_failed_sources.country)).alias("Countries")
)
df_failed_sources_combined = df_failed_sources_combined.withColumn(
    "Source_Country", F.expr("concat(source, ' (', Countries , ')')")
).select("Source_Country")

# COMMAND ----------

list_failed_sources_combined = df_failed_sources_combined.collect()
list_failed_sources_combined_values = []

for i in range(len(list_failed_sources_combined)):
    current_value = list_failed_sources_combined[i][0]
    list_failed_sources_combined_values.append(current_value)

list_failed_sources_combined = "; ".join(list_failed_sources_combined_values)

# COMMAND ----------

print(f"Failed sources detected: {list_failed_sources_combined}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Read RLS data from SQL Server and transform

# COMMAND ----------

db_query = """SELECT * FROM dbo.vusers_mailing"""

server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
)
database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

username = "powerapps_user"
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

try:
    collection = (
        spark.read.format("com.microsoft.sqlserver.jdbc.spark")
        .option("url", url)
        .option("query", db_query)
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)

collection.filter("country in ('GLOBAL', 'ADMINS')").select(
    collection.UserEmail
).dropDuplicates().createOrReplaceTempView("view_global")
collection.filter("country not in ('GLOBAL', 'ADMINS')").createOrReplaceTempView(
    "view_others"
)

# COMMAND ----------

query = """SELECT DISTINCT vo.UserEmail
FROM view_others vo
LEFT JOIN view_global vg ON vo.UserEmail = vg.UserEmail
WHERE vg.UserEmail IS NULL
  AND Country IN (SELECT DISTINCT Country FROM view_failed_sources_res)
ORDER BY 1"""

df_email_to = spark.sql(query)
df_email_to_cc = spark.sql("SELECT DISTINCT UserEmail FROM view_global ORDER BY 1")

# COMMAND ----------

list_email_to = df_email_to.collect()
list_email_to_values = []

for i in range(len(list_email_to)):
    current_value = list_email_to[i][0]
    list_email_to_values.append(current_value)

list_email_to = "; ".join(list_email_to_values)

print(list_email_to)

# COMMAND ----------

list_email_to_cc = df_email_to_cc.collect()
list_email_to_cc_values = []

for i in range(len(list_email_to_cc)):
    current_value = list_email_to_cc[i][0]
    list_email_to_cc_values.append(current_value)

list_email_to_cc = "; ".join(list_email_to_cc_values)

print(list_email_to_cc)

# COMMAND ----------

# MAGIC %md
# MAGIC # logic app trigger

# COMMAND ----------

# MAGIC %md
# MAGIC ## send e-mail to business

# COMMAND ----------

email_to = list_email_to
email_to_cc = list_email_to_cc

# email_to = 'jan.wojciechowski@reckitt.com'
# email_to_cc = 'monika.mularz@reckitt.com; daniel.jachyra@reckitt.com'

if email_to == "":
    email_to_bcc = email_to_cc
else:
    email_to_bcc = email_to + "; " + email_to_cc

# COMMAND ----------

print(email_to_bcc)

# COMMAND ----------

email_send_as = "dlpharmacockpitsquad@reckitt.com"

if environment.lower() == "dev":
    email_send_as = "akash.singh1@reckitt.com"
    email_to_bcc = "DLPharmaCockpit_DE@reckitt.com"

email_subject = "Trinity Pharmacy Cockpit refresh failure"
email_body = (
    "Hello,"
    + "<br><br>"
    + "This is to inform, that Pharmacy Cockpit refresh failed for the following data sources: {}".format(
        list_failed_sources_combined
    )
    + "."
    + "<br>"
    + " In result, the latest data is unavailable. We are working on solving the issue."
    + "<br><br>"
    + " We will keep you posted. Apologies for the inconvenience."
    + "<br><br>"
    + "Regards,"
    + "<br>"
    + "Pharmacy Cockpit Product Team"
    + "<br>"
    + "dlpharmacockpitsquad@reckitt.com"
    + "<br><br><br>"
    + "<i>This e-mail was generated automatically from prod Pharmacy Cockpit environment.</i>"
)

# task = { "message": email_body , "title": email_subject , "email_list": email_to, "send_as": email_send_as, "email_list_cc": email_to_cc,}
task = {
    "message": email_body,
    "title": email_subject,
    "email_list": email_send_as,
    "send_as": email_send_as,
    "email_list_bcc": email_to_bcc,
}
resp = requests.post(logic_app_post_url, json=task)
print(resp.status_code)

# COMMAND ----------

# MAGIC %md
# MAGIC ## send e-mail to dlpharmacockpitsquad@reckitt.com with business e-mail parameters

# COMMAND ----------

# email_send_as = "dlpharmacockpitsquad@reckitt.com"
# email_send_as = 'jan.wojciechowski@reckitt.com'

email_subject = "Trinity Pharmacy Cockpit refresh failure - recipients list"
email_body = email_to_bcc

# task = { "message": email_body , "title": email_subject , "email_list": email_to, "send_as": email_send_as, "email_list_cc": email_to_cc,}
task = {
    "message": email_body,
    "title": email_subject,
    "email_list": email_send_as,
    "send_as": email_send_as,
}
resp = requests.post(logic_app_post_url, json=task)
print(resp.status_code)
