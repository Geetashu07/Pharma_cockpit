# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ## Populate tables with 'Sales Exec - Master Data Management App' data
# MAGIC This notebook is used to populate tables with data maintained by Power Apps 'Sales Exec - Master Data Management App'. The notebook uses mapping.masterdataapp_v{mart_table_name}_logs_databricks sql server views in order to handle changes of mappings performed by user of the Power App mentioned above.
# MAGIC
# MAGIC ### Parameters
# MAGIC - countryList: list of countries to apply mappings to (take advantage of table partitions)
# MAGIC - periodDays: number of days history to map, False for all, positive integer for that many days history
# MAGIC - schemaName: schema name of table eg mart
# MAGIC - source: source system of data (take advatnage of table partitions)
# MAGIC - tableName: name of table eg relatedproduct
# MAGIC - mergeAttributes: attributes used to perform merge between tables; use '|' separator!

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("schemaName", "mart")
dbutils.widgets.text("tableName", "False")
dbutils.widgets.text("countryList", "('RU')")
dbutils.widgets.text("periodDays", "False")
dbutils.widgets.text("sources", "False")
dbutils.widgets.text("mergeAttributes", "Id|Id2")
dbutils.widgets.text("environment", "dev")

# assign variables for use with python
country_list = dbutils.widgets.get("countryList")
period_days = dbutils.widgets.get("periodDays")
schema_name = dbutils.widgets.get(
    "schemaName"
).lower()  # schema and table names are all lower case in dictionary
table_name = dbutils.widgets.get("tableName").lower()
sources = dbutils.widgets.get("sources")
merge_attributes = dbutils.widgets.get("mergeAttributes").lower()
environment = dbutils.widgets.get("environment").lower()
env = dbutils.widgets.get("environment").upper()

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# MAGIC %md
# MAGIC ## Get master data mappings from sql server
# MAGIC Connect to the corresponding log table for tableName provided in the parameter and fetch the data. Create a view. If the log table contains no data for given countries and sources - close the notebook.

# COMMAND ----------

trinitySchemaName = f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold"
trinityTableName = f"{schema_name}_{table_name}"

# COMMAND ----------

# transform sources parameter to the following format: ('Softserve','Newspage_HC')
sources_raw = sources[1:-1]
sources_list = sources_raw.split(",")

sources_list_quotes = []

for src in sources_list:
    src = "'" + src.strip() + "'"
    sources_list_quotes.append(src)

sources_str = ",".join(sources_list_quotes)
sources_str = "(" + sources_str + ")"

# COMMAND ----------

server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
)

database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

table_log_name = "mapping.masterdataapp_v" + table_name + "_logs_databricks"
print(table_log_name)

username = "powerapps_user"
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

try:
    collection = (
        spark.read.format("com.microsoft.sqlserver.jdbc.spark")
        .option("url", url)
        .option("query", f"SELECT * FROM {table_log_name}")
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)


collection.createOrReplaceTempView("masterdataapp_logs")

# COMMAND ----------

# PeriodDays is used to limit the dataset being analysed (basing on the changedate attribute from the logs).
if period_days == "False":
    q_perioddays = ""
else:
    q_perioddays = " AND DATEDIFF(current_timestamp(), changedate) <= " + period_days

# print(source_formatted)
test_query = """SELECT * FROM masterdataapp_logs WHERE Source IN {2} AND Country IN {0}{1}""".format(
    country_list, q_perioddays, sources_str
)
# print(test_query)
mappingCount = spark.sql(test_query).count()

# if  no mappings returned by query, exit notebook
if mappingCount == 0:
    dbutils.notebook.exit("No mappings to be applied")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Prepare merge condition
# MAGIC Split mergeAttributes parameter and use it for merge condition preparation.

# COMMAND ----------

# prepare merge condition
if len(merge_attributes) != 0 or merge_attributes == False:
    marge_attributes_list = merge_attributes.split("|")
else:
    raise ValueError(
        "A very specific bad thing happened - merge attributes list is empty."
    )

q_merge_on = ""
q_merge_on_first_obj = marge_attributes_list[0]

for attr in marge_attributes_list:
    if attr == q_merge_on_first_obj:
        q_merge_on += "trg." + attr + " = " + "src." + attr
    else:
        q_merge_on += " AND " + "trg." + attr + " = " + "src." + attr

q_merge_on += " AND trg.Source = src.Source AND trg.Country = src.Country"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gather information about columns to merge
# MAGIC Columns to merge are being prepared basing on sql server logs table structure. Logid, changetype and changedate are technical columns, that should be ommited. Business attributes are used for merge statement preparation (update, insert and delete).

# COMMAND ----------

columns_table = [
    i.col_name.lower()
    for i in spark.sql("SHOW COLUMNS FROM masterdataapp_logs").collect()
]
columns_table = [
    i for i in columns_table if i not in ("logid", "changetype", "changedate")
]
columns_table_first_element = columns_table[0]
columns_table_last_element = columns_table[len(columns_table) - 1]

# COMMAND ----------

q_insert = ""
q_values = ""
q_update = ""

for ct in columns_table:
    if ct == columns_table_first_element:
        q_insert += "(" + ct
        q_values += "(" + "src." + ct
    elif ct == columns_table_last_element:
        q_insert += ", " + ct + ")"
        q_values += ", src." + ct + ")"
        q_update += "trg." + ct + " = " + "src." + ct
    else:
        q_insert += ", " + ct
        q_values += ", " + "src." + ct
        q_update += "trg." + ct + " = " + "src." + ct + ", "

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

# MAGIC %md
# MAGIC ## Perform merge statement - insert + update
# MAGIC Perform merge with given conditions. In the log view, there is an attribute 'changetype' that indicates operation to be performed.

# COMMAND ----------

# construct merge statement
# use periodDays!
merge_statement = """
MERGE INTO {0}.{1} AS trg 
USING (SELECT * FROM masterdataapp_logs WHERE changetype = 'insert' AND Source IN {8} AND Country IN {6}{7}) AS src 
  ON {2}
WHEN MATCHED THEN 
  UPDATE SET {5}
WHEN NOT MATCHED THEN 
  INSERT {3} 
  VALUES {4} 
""".format(
    trinitySchemaName,
    trinityTableName,
    q_merge_on,
    q_insert,
    q_values,
    q_update,
    country_list,
    q_perioddays,
    sources_str,
)

print(merge_statement)

# COMMAND ----------

spark.sql(merge_statement)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Perform merge statement - delete
# MAGIC Delete mappings accordingly to the logs.

# COMMAND ----------

# construct merge statement
# use period days!
delete_statement = """
MERGE INTO {0}.{1} AS trg 
USING (SELECT * FROM masterdataapp_logs WHERE changetype = 'delete' AND Source IN {5} AND Country IN {3}{4}) AS src 
  ON {2}
WHEN MATCHED THEN
   UPDATE SET trg.IgnoreMap = src.IgnoreMap
""".format(
    trinitySchemaName,
    trinityTableName,
    q_merge_on,
    country_list,
    q_perioddays,
    sources_str,
)

print(delete_statement)

# COMMAND ----------

spark.sql(delete_statement)
