# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ### UpdateCurrentAccountId
# MAGIC This notebook fullfils the requirement of Newspage_PH markets referring to the logic of changing POSCodes over time. Due to business reasons the same physical customer can be assigned with a new POSCode. In mart.accounthistory_2.ExternalId4 attributes there is stored an info about the previous POSCode (which is named OldPOSCode in PARTNERPOS files). This notebook builds relationships between changed POSCodes and updates mart.accounthistory_2.CurrentAccountId (and CurrentAccountSrcId) with the newest version. The list of tables and attributes that are updated are stored in UpdateCurrentAccountIdQueries notebook.
# MAGIC
# MAGIC This notebook reads POSCode - OldPOSCode (ExecAccountId - ExternalId4) relationship from mart.accounthistory_2 table, builds hierarchies for POSCodes that have changed over time and performs updateds on mart.accounthistory_2.CurrentAccountId column.
# MAGIC
# MAGIC THe notebook can be executed in two modes, depeding on a lag value:
# MAGIC - when lag parameter is set to auto or false - the notebook reads data from entire mart.accounthistory_2 table for every market listed in successful_countries widget
# MAGIC - when lag parameter contains a list of digits separated with a comma - the notebook reads data from mart.accounthistory_2 table for every market listed in successful_countries widget with a filter '>=' on a StartDate; this is because when a new OldPOSCode appears, a new row with a new StartDate is created in the table - so we can process this data incrementally

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime

from pyspark.sql.functions import lit
from pyspark.sql.types import StringType, StructField, StructType

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets
# MAGIC - array_of_tenants - contains a list of currently processed sources by SalesExOuter ADF pipeline. Based on this data the notebook is able to process an existing, specific source-country combination;
# MAGIC
# MAGIC e.x.
# MAGIC [{"active":"1","interface":"Newspage_HC","tenant":"Newspage_HC_MX","countries":"('MX')"},{"active":"1","interface":"Newspage_PH","tenant":"Newspage_PH_FR","countries":"('FR')"},{"active":"1","interface":"Newspage_PH","tenant":"Newspage_PH_IT","countries":"('IT')"}]
# MAGIC
# MAGIC
# MAGIC
# MAGIC - lag - ADF parameter allowing to decide whether data from mart.accounthistory_2 should be processed incrementally or in a full mode
# MAGIC
# MAGIC e.x.
# MAGIC 0,1,2
# MAGIC
# MAGIC - successful_countries - countries successfuly processed by a BronzeToSilver pipeline in the following format:
# MAGIC
# MAGIC e.x.
# MAGIC ('FR','IT')

# COMMAND ----------

dbutils.widgets.text("array_of_tenants", "", "")
# [{"active":"1","interface":"Newspage_HC","tenant":"Newspage_HC_MX","countries":"('MX')"},{"active":"1","interface":"Newspage_PH","tenant":"Newspage_PH_FR","countries":"('FR')"},{"active":"1","interface":"Newspage_PH","tenant":"Newspage_PH_IT","countries":"('IT')"}]
dbutils.widgets.text(
    "lag", "auto", ""
)  # only evalates for auto / false and 0,1,2,3..... values
dbutils.widgets.text("successful_countries", "('FR','IT')", "")
dbutils.widgets.text("environment", "dev")

environment = dbutils.widgets.get("environment")

# set variables for further processing
p_lag = dbutils.widgets.get("lag")
p_countries = dbutils.widgets.get("successful_countries")
p_array_of_tenants = dbutils.widgets.get("array_of_tenants")
ld_tenants = eval(p_array_of_tenants)
source = "Newspage_PH"

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


# The function parses data from 'successful_countries' into a list
def parseCountriesToList(country_list_string):
    country_list_string = country_list_string[1:-1]
    country_list = country_list_string.replace("'", "").split(",")
    country_list = list(set(country_list))
    return country_list


# The function filters array_of_tenants. The assumption is, that we filter out the tenants that are inactive, different than Newspage_PH or they are not present on 'successful_countries' list
def filterArrayOfTenants(
    list_of_dict_of_tenants, successfuly_processed_countries, source
):
    list_of_tenants_filtered = []
    for i in list_of_dict_of_tenants:
        if (i["active"] == "1" and i["interface"] == source) and parseCountriesToList(
            i["countries"]
        )[0] in successfuly_processed_countries:
            i = {
                "source": i["interface"],
                "country": parseCountriesToList(i["countries"])[0],
                "tenant": i["tenant"],
            }
            list_of_tenants_filtered.append(i)
    return list_of_tenants_filtered


# The function executes a query that reads ExecAccountId-ExternalId4 data from mart.accounthistory_2 for a given tenant with a predicate on StartDate given as a parameter # to ingore acc_start_date_predicate, logic has changed (2024-02-15)
def accountQueryForOldPOSCodes(tenant_dict, acc_start_date_predicate):
    acc_query = f"""
      SELECT DISTINCT ExecAccountId AS POSCode, CONCAT('{tenant_dict['tenant']}', '_', ExternalId4) AS OldPOSCode, ExecAccountSrcId AS SrcPOSCode, ExternalId4 AS SrcOldPOSCode, Country, Source
      FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_accounthistory_2
      WHERE Country = '{tenant_dict['country']}' AND Source = '{tenant_dict['source']}' AND ExternalId4 IS NOT NULL {acc_start_date_predicate}"""

    acc_df = spark.sql(acc_query)
    return acc_df


# The function recursively builds hierarchy for customer's ids. The hierarchy is being built until a counter (that counts records for which a new version for id exists) == 0
def buildPOSCodeHierarchy(df_accounts_with_old_poscodes, counter):
    spark.sql("DROP VIEW IF EXISTS hier_main")
    df_accounts_with_old_poscodes.createOrReplaceTempView("hier_main")

    recursive_query = """
    --CREATE OR REPLACE TEMPORARY VIEW hier_main AS 
    SELECT a.OldPosCode, a.SrcOldPosCode, b.POSCode AS AnyNewerPosCode, COALESCE(b.PosCode, a.POSCode) POSCode, COALESCE(b.SrcPosCode, a.SrcPOSCode) SrcPOSCode, a.Country, a.Source
    FROM hier_main a
    LEFT JOIN hier_main b on a.POSCode = b.OldPosCode"""

    while counter > 0:
        # spark.sql(recursive_query)
        # df_recursive = spark.table('hier_main')
        # counter = df_recursive.filter("AnyNewerPosCode IS NOT NULL").count()
        df_recursive = spark.sql(recursive_query)
        df_recursive.createOrReplaceTempView("hier_main")
        counter = df_recursive.filter("AnyNewerPosCode IS NOT NULL").count()
    return df_recursive


# The function creates an empty dataframe for storing ids hierarchies; POSCode and SrcPOSCode attributes contain calculated id in the newest version (let's call it 'final POS' for documetation purposes)
def createEmptyDFForPOSCodeHierarchy():
    columns = StructType(
        [
            StructField("OldPosCode", StringType(), False),
            StructField("SrcOldPosCode", StringType(), False),
            StructField("POSCode", StringType(), False),
            StructField("SrcPOSCode", StringType(), False),
            StructField("Country", StringType(), False),
            StructField("Source", StringType(), False),
        ]
    )
    df = spark.createDataFrame("", schema=columns)
    return df


# This function returns a minimum date calculated based on lag parameter
def setMinStartDate(lag):
    lag_list = p_lag.split(",")
    lag_list = [int(i.strip()) for i in lag_list]
    dates = [
        ((datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%Y%m%d"))
        for i in lag_list
    ]
    return min(dates)


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

l_countries = parseCountriesToList(p_countries)

update_queries = {
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_accounthistory_2": f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_accounthistory_2 AS tgt USING POSCodeHierarchy src
                            ON tgt.ExecAccountId = src.OldPosCode
                                AND tgt.Source = src.Source
                                AND tgt.Country = src.Country
                            WHEN MATCHED THEN UPDATE SET
                                tgt.CurrentAccountId = src.POSCode,
                                tgt.CurrentAccountSrcId = src.SrcPOSCode"""
}

# COMMAND ----------

# filter out tenants that will not be processed
# showing tenants to be processed

final_list_of_tentants = filterArrayOfTenants(ld_tenants, l_countries, source)
final_list_of_tentants

# COMMAND ----------

# set up a predicate based on StartDate

acc_start_date_predicate = ""
if p_lag.lower() in ("auto", "false"):
    acc_start_date_predicate = ""
else:
    acc_start_date_predicate = setMinStartDate(p_lag)
    acc_start_date_predicate = f"AND StartDate >= '{acc_start_date_predicate}'"

# COMMAND ----------

# build id hierarchies

df_union = createEmptyDFForPOSCodeHierarchy()
for ten in final_list_of_tentants:
    df_changed_poscodes = accountQueryForOldPOSCodes(ten, acc_start_date_predicate)
    # display(df_changed_poscodes)

    counter = df_changed_poscodes.count()
    if counter == 0:
        print(f"No hierarchy to be performed for {ten}")
        continue
    else:
        print(f"Building hierarchy for {ten}")
        df = buildPOSCodeHierarchy(df_changed_poscodes, counter)
        df = df.drop("AnyNewerPosCode")
        df_union = df_union.union(df)
        df_union.createOrReplaceTempView("POSCodeHierarchy")

if df_union.count() == 0:
    dbutils.notebook.exit("No key updates detected. Skipping process.")

# display prepared hierarchies; POSCode and SrcPOSCode attributes contain final POSCodes; OldPosCode and SrcOldPosCode values will be updated in fact tables

display(df_union)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

# perform updates on fact tables

for i in update_queries:
    spark.sql(update_queries[i])
    print(f"{i} updated.")
