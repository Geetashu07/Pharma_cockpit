# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from ast import literal_eval

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source", "")
dbutils.widgets.text("countryList", "")
dbutils.widgets.text("table", "")
dbutils.widgets.text("environment", "dev")


countryList = dbutils.widgets.get("countryList")
source = dbutils.widgets.get("source")
table = dbutils.widgets.get("table")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def leval(string):
    """Function that is used to convert string 'False' to python boolean variable False"""
    try:
        return literal_eval(string)
    except:
        return string


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# construct a list of where statements, LOV mappings will be applied to records that have these conditions
# if changing widgets and re executing, all commands above must be run for the parsing to work (because of how source variable is manipulated in a few stages)

where = []
if leval(countryList):
    where += ["country in {}".format(countryList)]
if leval(source):
    if "(" not in source:
        source = "('" + source + "')"
    if "," in source:
        source = str(
            tuple([i.strip() for i in leval(source).strip("(").strip(")").split(",")])
        )
    if "(" in source and "," not in source:
        source = "('" + str(leval(source).strip("(").strip(")")) + "')"

    where += ["source in {}".format(source)]

# parse the list of where clauses into a statement that can be attatched to sql query
if where == []:
    mergeAssist = ""
else:
    merge = ["TGT.{}".format(clause) for clause in where]
    mergeAssist = " AND " + " AND ".join(merge)

print(mergeAssist)

# COMMAND ----------

# MAGIC %md
# MAGIC # Update pre-calculated mapping

# COMMAND ----------

# MAGIC %md
# MAGIC ## SAP PLANTO MAPPINGS

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE or replace TEMP VIEW SapAccountMap AS
# MAGIC with AccountWithSAP as (
# MAGIC select * from (
# MAGIC SELECT distinct ExecAccountId,SAPPlanTo,country
# MAGIC ,row_number() OVER (PARTITION BY (ExecAccountId) ORDER BY LastModifiedDate DESC) as ROWNUM
# MAGIC FROM trinity_${environment}_domain_sales.sales_pharma_cockpit_gold.mart_$table
# MAGIC where SAPPlanTo is not null
# MAGIC ) where ROWNUM =1
# MAGIC ),
# MAGIC first_AccountId as (
# MAGIC select ExecAccountId,SAPPlanTo from (
# MAGIC select
# MAGIC ExecAccountId,
# MAGIC SAPPlanTo
# MAGIC ,row_number() OVER (PARTITION BY (SAPPlanTo) ORDER BY Status,LastModifiedDate DESC) as ROWNUM
# MAGIC ,row_number() OVER (PARTITION BY (ExecAccountId) ORDER BY LastModifiedDate DESC) as ROWNUM_2
# MAGIC from trinity_${environment}_domain_sales.sales_pharma_cockpit_gold.mart_$table
# MAGIC where SAPPlanTo is not null
# MAGIC )
# MAGIC where ROWNUM = 1 and ROWNUM_2 = 1
# MAGIC
# MAGIC )
# MAGIC
# MAGIC select
# MAGIC a.ExecAccountId
# MAGIC ,b.ExecAccountId as SAP_correctedId
# MAGIC ,country
# MAGIC from AccountWithSAP a
# MAGIC left join first_AccountId b on a.SAPPlanTo=b.SAPPlanTo

# COMMAND ----------

sql_query1 = f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_{table} AS TGT USING SapAccountMap AS SRC
ON TGT.ExecAccountId = SRC.ExecAccountId {mergeAssist} and TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
TGT.IntelligentMapId = SRC.SAP_correctedId,
TGT.IntelligentMapLastUpd = CURRENT_TIMESTAMP()"""

print(sql_query1)

spark.sql(sql_query1)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Update intelligent mappings

# COMMAND ----------

# MAGIC %sql
# MAGIC --filter table for highest rated similarity, where tie map to earliest accountid (alphabetically)
# MAGIC
# MAGIC CREATE or replace TEMP VIEW intelligentMap AS
# MAGIC SELECT *
# MAGIC FROM
# MAGIC (
# MAGIC SELECT *,
# MAGIC RANK() OVER (PARTITION BY idB ORDER BY addressSimilarity DESC, ida) AS rank
# MAGIC FROM trinity_${environment}_domain_sales.sales_pharma_cockpit_gold.accountMapping_addressDuplicates
# MAGIC WHERE addressSimilarity >0.98
# MAGIC AND ida < idb
# MAGIC )WHERE rank = 1

# COMMAND ----------

sql_query2 = f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_{table} AS TGT USING intelligentMap AS SRC
ON TGT.ExecAccountId = SRC.idb and TGT.Country = SRC.Country  {mergeAssist}
WHEN MATCHED THEN UPDATE SET
TGT.IntelligentMapId = SRC.ida,
TGT.IntelligentMapLastUpd = CURRENT_TIMESTAMP()"""

print(sql_query2)

spark.sql(sql_query2)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Update manual mappings

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE or replace TEMP VIEW manualMap AS
# MAGIC SELECT * FROM
# MAGIC (
# MAGIC SELECT *,
# MAGIC RANK() OVER (PARTITION BY idB ORDER BY ida) AS rank
# MAGIC FROM trinity_${environment}_domain_sales.sales_pharma_cockpit_gold.accountMapping_addressManualMap
# MAGIC WHERE match = 1
# MAGIC )
# MAGIC WHERE rank = 1

# COMMAND ----------

sql_query3 = f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_{table} AS TGT USING manualMap AS SRC
ON TGT.execAccountId = SRC.idb and TGT.Country = SRC.Country {mergeAssist}
WHEN MATCHED THEN UPDATE SET
TGT.ManualMapId =SRC.ida"""

print(sql_query3)

spark.sql(sql_query3)

# COMMAND ----------

# MAGIC %md
# MAGIC ## update account id

# COMMAND ----------

if mergeAssist != "":
    mergeAssist = " WHERE " + mergeAssist.strip(" AND")

# COMMAND ----------

sql_query4 = f"""UPDATE trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_{table} AS TGT
SET AccountID = coalesce(ManualMapId, IntelligentMapId, StraightThroughMapId, AccountID) 
 {mergeAssist}"""

print(sql_query4)
spark.sql(sql_query4)

# COMMAND ----------

# MAGIC %md
# MAGIC # to do
# MAGIC - make better view (that takes away all instances of idb if idb exists in manualmap)
# MAGIC - change name of column intelligentmaplast update to map laste update
# MAGIC - figure out query for override column
# MAGIC - orchestrate pipeline to update daily/weekly
# MAGIC - delete dummy data

# COMMAND ----------

# %sql

# CREATE OR REPLACE VIEW `mart`.`addressPresent`(addressSimilarity, idA, idB, accountAddressA, accountAddressB, country, sourceA, sourceB) AS
# SELECT
#       t3.addressSimilarity,
#       t3.idA,
#       t3.idB,
#       t3.accountAddressA,
#       t3.accountAddressB,
#       t3.country,
#       t3.sourceA,
#       t3.sourceB
# FROM(
#       SELECT DISTINCT(*) FROM(
#            SELECT
#           t1.addressSimilarity,
#           t1.idA,
#           t1.idB,
#           t1.accountAddressA,
#           t1.accountAddressB,
#           t1.country,
#           t1.sourceA,
#           t1.sourceB,
#           RANK() OVER (PARTITION BY t1.idB ORDER BY t1.addressSimilarity DESC, t1.idA ASC) rnk
#           FROM mart.addressDuplicates t1
#            LEFT JOIN (SELECT * FROM mart.addressManualMap WHERE match = 1) t2
#            ON t1.idB = t2.idB
#          WHERE t2.match IS NULL
#           )) t3
#         LEFT JOIN mart.addressManualMap t4 ON t3.idA = t4.idA AND t3.idB = t4.idB
#         WHERE t4.match IS null  AND t3.rnk<=10
