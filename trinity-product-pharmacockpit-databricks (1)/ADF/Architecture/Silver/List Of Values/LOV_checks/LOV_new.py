# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ## Populate LOV columns
# MAGIC This notebook is used to populate values that are mapped from LOV columns. Where there is a column ending \_LOV there is an identically named column without the \_LOV at the end. Using the LOV values and a mapping dictionary (populate using the LOV app), we will populate the values of target columns (same name without \_LOV at the end)
# MAGIC
# MAGIC ### Parameters
# MAGIC - countryList: list of countries to apply mappings to (take advantage of table partitions)
# MAGIC - periodDays: number of days history to map, False for all, positive integer for that many days history
# MAGIC - schemName: schema name of table eg mart
# MAGIC - source: source system of data (take advatnage of table partitions)
# MAGIC - tableName: name of table eg call
# MAGIC
# MAGIC NOTE: If there is a merge error when merging mappings it is because there are duplicate id's with conlicting LOV values being mapped. This can be resolved by deduplicating the target table.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from ast import literal_eval

from pyspark.sql import Window
from pyspark.sql.functions import (
    collect_list,
    desc,
    map_from_entries,
    row_number,
    struct,
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("schemaName", "mart")
dbutils.widgets.text("tableName", "False")
dbutils.widgets.text("countryList", "('RU')")
dbutils.widgets.text("periodDays", "False")
dbutils.widgets.text("source", "False")
dbutils.widgets.text("writeKey", "False")
dbutils.widgets.text("environment", "dev")
# dbutils.widgets.text("env", "DEV")

# assign variables for use with python
countryList = dbutils.widgets.get("countryList")
periodDays = dbutils.widgets.get("periodDays")
schemaName = dbutils.widgets.get(
    "schemaName"
).lower()  # schema and table names are all lower case in dictionary
tableName = dbutils.widgets.get("tableName").lower()
source = dbutils.widgets.get("source")
writeKey = dbutils.widgets.get("writeKey").lower()
var_environment = dbutils.widgets.get("environment")
catalog_name = f"trinity_{var_environment}_domain_sales"  # catalog name
catalog_schema = "sales_pharma_cockpit_gold"  # catalog schema name
env = dbutils.widgets.get("environment").upper()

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


# function to merge dictionaries using map reduce


def merge_two_dicts(x, y):
    z = x.copy()  # start with x's keys and values
    z.update(y)  # modifies z with y's keys and values & returns None
    return z


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

source_formatted = str(
    tuple([i.strip() for i in leval(source).strip("(").strip(")").split(",")])
).replace(",)", ")")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Get mappings from sql server
# MAGIC The mapping dictionary is sourced from sql server. Query the mapping dictionary for mappings corresponding to the tableName paramater, create the temp table mappings. If mappings table has no records nothing can be mapped, exit the notebook.
# MAGIC
# MAGIC Check the target table for \_LOV columns too, create a list that is the intersection of the LOV columns in the mappings able and the LOV columns in the target table, this list is the list for which we can apply mappings.

# COMMAND ----------

# server_name = "jdbc:sqlserver://rbsalesexesql01.database.windows.net"

# env = 'DEV'
server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    env, "-product" if "prod" in env.lower() else ""
)

database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

table_name = "dbo.account"
username = "powerapps_user"
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

try:
    collection = (
        spark.read.format("com.microsoft.sqlserver.jdbc.spark")
        .option("url", url)
        .option(
            "query",
            "SELECT * FROM mapping.mappedvalueslov WITH (NOLOCK) WHERE tableName = '{}' and source IN {}".format(
                dbutils.widgets.get("tableName"), source_formatted
            ),
        )
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)

collection.createOrReplaceTempView("mappings")

# COMMAND ----------

mappingCount = spark.sql("SELECT * FROM mappings").count()

# if  no mappings returned by query, exit notebook
if mappingCount == 0:
    dbutils.notebook.exit("No mappings to be applied")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check target table for LOV columns (determine which columns can have mappings applied)
# MAGIC Exit notebook if nothing can be mapped

# COMMAND ----------

# all target columns for which mappings exist in mapping dictionary
columnsMapping = [
    i.columnName.lower()
    for i in spark.sql("SELECT DISTINCT columnName FROM mappings").collect()
]
print("Columns in mapping dictionary: {}".format(list(set(columnsMapping))))

# get all columns from target table
print("Collecting columns from target table...")
columnsTable = [
    i.col_name.lower()
    for i in spark.sql(
        "SHOW COLUMNS FROM {0}.{1}.{2}_{3}".format(
            catalog_name, catalog_schema, schemaName, tableName
        )
    ).collect()
]

# the intersection of above lists is the list of columns for which we can apply mappings
columns = list(set(columnsTable) & set(columnsMapping))
print("Columns for which mappings will be applied: {}".format(columns))

# if the coluns list is empty there are no mappings to apply and we can exit notebook
if columns == []:
    dbutils.notebook.exit("Nothing to map.")

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# MAGIC %md
# MAGIC ## Construct mapping dictionary with mappings from sql server
# MAGIC
# MAGIC Convert to rdd, use map reduce functions to create dictionaries for mapping

# COMMAND ----------

# Get table mappings as Spark DataFrame
df1 = spark.sql(
    """
    SELECT 
        LOWER(tableName) AS tableName, 
        LOWER(columnName) AS columnName, 
        LOWER(columnValue) AS columnValue, 
        country,
        source,
        mapsTo,
        dateMapped
    FROM mappings
"""
)

# Create a dictionary of mappings for each table, column, and country combination

window_spec = Window.partitionBy(
    "tableName", "columnName", "country", "columnValue"
).orderBy(desc("dateMapped"))


df2 = (
    df1.withColumn("row_num", row_number().over(window_spec))
    .filter("row_num == 1")
    .groupBy("tableName", "columnName", "country", "source")
    .agg(
        map_from_entries(collect_list(struct("columnValue", "mapsTo"))).alias(
            "mappings"
        )
    )
)
# Create a subquery to handle the inner aggregation
subquery = df2.groupBy("tableName", "columnName", "source").agg(
    map_from_entries(collect_list(struct("country", "mappings"))).alias(
        "country_mapping"
    )
)

# Merge dictionaries for each table and column
df3 = subquery.groupBy("tableName", "columnName").agg(
    map_from_entries(collect_list(struct("source", "country_mapping"))).alias(
        "country_mapping"
    )
)

# Convert to SQL temporary view
df3.createOrReplaceTempView("stage")

# Convert all table names and column names to lower case
spark.sql(
    """
    CREATE OR REPLACE TEMP VIEW lovDictionary AS 
    SELECT 
        LOWER(tableName) AS tableName,
        LOWER(columnName) AS columnName,
        country_mapping as mapping
    FROM stage
"""
)

spark.sql("CACHE TABLE lovDictionary")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT * FROM lovDictionary

# COMMAND ----------

# MAGIC %md
# MAGIC ## Parse paramaters into where statements, apply mappings for this data subset

# COMMAND ----------

# construct a list of where statements, LOV mappings will be applied to records that have these conditions
# if changing widgets and re executing, all commands above must be run for the parsing to work (because of how source variable is manipulated in a few stages)

where = []
if leval(countryList):
    where += ["country in {}".format(countryList)]
if leval(periodDays):
    where += ["ETLDate > DATE_ADD(CURRENT_TIMESTAMP(), -{})".format(periodDays)]
if leval(source):
    source_c = str(
        tuple([i.strip() for i in leval(source).strip("(").strip(")").split(",")])
    ).replace(",)", ")")

    where += ["source in {}".format(source_c)]

print("where: {}".format(where))

# parse the list of where clauses into a statement that can be attatched to sql query
if where == []:
    whereClause = ""
else:
    where_clauses = [
        "{}_{}.{}".format(schemaName, tableName, clause) for clause in where
    ]
    whereClause = " AND ".join(where_clauses)

print(whereClause)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Stage mappings for merge into target
# MAGIC When accessing values of the dictionary we need to convert bools and nulls to strings to create a consistent data type for merging

# COMMAND ----------

# Create the keys and join key to handle composite keys
key = writeKey.split(";")
if len(key) > 1:
    keys = ",".join(key)
    joinKeys = [
        schemaName + "_" + tableName + "." + col + " = SRC." + col for col in key
    ]
    joinKey = " AND ".join(joinKeys)

else:
    keys = writeKey
    joinKey = schemaName + "_" + tableName + "." + writeKey + " = SRC." + writeKey

print(keys)
print(joinKey)

# COMMAND ----------

# determine source and target column names for each target mapping column
tableNamefull = schemaName + "_" + tableName
catalog_namewithschema = catalog_name + "." + catalog_schema
source_target = spark.sql(
    """SELECT DISTINCT sourceColumnName, columnName
                          FROM {}.lov_unmappedlov
                          WHERE LOWER(columnName) IN ('{}')
                          AND LOWER(tableName) = '{}'
                          """.format(
        catalog_namewithschema, "', '".join(columns), tableName
    )
).collect()

source_target = [[i.sourceColumnName, i.columnName] for i in source_target]

print(source_target)

# COMMAND ----------

if len(source_target) == 0:
    dbutils.notebook.exit("No mappings to be applied")

# COMMAND ----------

# create one view for each mapping dictionary (so they can be cross joined with target table to apply mappings)
for col in columns:
    spark.sql(
        "CREATE OR REPLACE TEMP VIEW {0}Dict AS SELECT mapping AS {0}Dict FROM lovDictionary WHERE columnName = '{0}' ".format(
            col, tableNamefull
        )
    )


# create a query that joins dictionaries onto table and uses country and source value to access relevant target value in mapping dict to perform mapping
# save as temp view for merging

# null converted to strings ('NULL') for mappings, bools converted to TRUE and FALSE,  need to convert to string here also to access mapping

# source_target_map groups multiple target columns that depend on the same source column into a single list, creating a dictionary. This approach eliminates duplicate entries of source columns.
source_target_map = {}
for c in source_target:
    if c[0] in source_target_map:
        source_target_map[c[0]].append(c[1])
    else:
        source_target_map[c[0]] = [c[1]]

print(source_target_map)

columnQuery = [
    ",".join(
        [
            f"{c[0]}",
            ",".join(
                [
                    f"{to_be_mapped_col}Dict[Source][country][(CASE WHEN {c[0]} IS NULL THEN 'null' ELSE LOWER(STRING({c[0]})) END)] AS new{to_be_mapped_col}"
                    for to_be_mapped_col in c[1]
                ]
            ),
        ]
    )
    for c in source_target_map.items()
]

joinQuery = ["CROSS JOIN {}Dict ".format(c) for c in columns]
columnQuery = ",\n".join(columnQuery)
joinQuery = "\n".join(joinQuery)


queryStage = """CREATE OR REPLACE TEMP VIEW mergeStage AS
SELECT DISTINCT(*) FROM (
SELECT
{4}, country, 
{1}
FROM {6}.{7}.{0}
{2}
WHERE
{3}
)
""".format(
    tableNamefull,
    columnQuery,
    joinQuery,
    whereClause,
    keys,
    schemaName,
    catalog_name,
    catalog_schema,
)

# If there are duplicates with conflicting LOV values then merging mappings will result in merge error
# this query removes any duplicate keys from the merge view (they will not be mapped until duplicates are resolved and process is rerun)
queryStage2 = """ CREATE OR REPLACE TEMP VIEW mergeFinal AS
SELECT * 
FROM (
    SELECT *, 
          COUNT({0}) OVER (PARTITION BY {0}) AS cnt
    FROM mergeStage
    )
WHERE cnt=1
""".format(
    keys
)

print(queryStage)
spark.sql(queryStage)
print(queryStage2)
spark.sql(queryStage2)
spark.sql("CACHE TABLE mergeFinal")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- review output
# MAGIC -- SELECT * FROM mergeFinal

# COMMAND ----------

# MAGIC %md
# MAGIC ## Construct merge query to merge staged data into target

# COMMAND ----------

# update columns
update = ", ".join(
    [
        "{0}.{1} = SRC.new{1}".format(schemaName + "_" + tableName, col[1])
        for col in source_target
    ]
)

# clause to add to merge statement
if where == []:
    mergeAssist = ""
else:
    mergeAssist = "AND " + whereClause

# construct merge statement
merge_statement = """
MERGE INTO {5}.{6}.{4}_{0}
USING mergeFinal AS SRC
ON {3} 
{1}
WHEN MATCHED THEN UPDATE SET
{2}
""".format(
    tableName, mergeAssist, update, joinKey, schemaName, catalog_name, catalog_schema
)


print(merge_statement)

# COMMAND ----------

# MAGIC %md
# MAGIC # Execute merge

# COMMAND ----------

# merge mappings into target
spark.sql(merge_statement)

# COMMAND ----------

# MAGIC %md
# MAGIC # Coalesce columns
# MAGIC - Using the table mapping.coalescelov, perform a coalesce operation on custom column selection.

# COMMAND ----------

# server_name = "jdbc:sqlserver://rbsalesexesql01.database.windows.net"
# database_name = "rbsalesexecprodpowerapps01"
server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    env, "-product" if "prod" in env.lower() else ""
)

database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

table_name = "dbo.account"
username = "powerapps_user"
# password =  dbutils.secrets.get("akv", "sqldb-powerappsuser-pass") # Please specify password here
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

try:
    collection = (
        spark.read.format("com.microsoft.sqlserver.jdbc.spark")
        .option("url", url)
        .option(
            "query",
            "SELECT * FROM mapping.coalescelov WITH (NOLOCK) WHERE tableName = '{}'".format(
                dbutils.widgets.get("tableName")
            ),
        )
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)


collection.createOrReplaceTempView("coalescelov")

# COMMAND ----------

df = spark.sql("select * from coalescelov")

# if at least one coalesce operations is required
if df.count() > 0:
    df = df.collect()
    # create two lists of columns
    first = [i.firstArgument for i in df]
    second = [i.secondArgument for i in df]

    # for each first second, create a statement to be passed to update query
    operations = []
    for f, s in zip(first, second):
        operations.append(f"{f} = COALESCE({f}, {s})")

    combine_ops = ", ".join(operations)

    # create where clause
    if whereClause != "":
        coalesceWhere = " WHERE " + whereClause
    else:
        coalesceWhere = whereClause

    # create coalesce query and execute
    query = f"""
        UPDATE {catalog_namewithschema}.{tableNamefull}
        SET {combine_ops}
        {coalesceWhere}
    """

    print(query)
    spark.sql(query)
