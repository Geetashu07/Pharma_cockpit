# Databricks notebook source
import warnings


def show_notebook_deprecation_warning():
    warning_message = """
    ⚠️ DEPRECATION WARNING ⚠️
    This notebook is deprecated and should not be used.
    Please update your workflows to use the new version at: trinity-product-pharmacockpit-databricks/ADF/Architecture/Silver/List Of Values/LOV_checks/LOV_new.py
    """
    warnings.warn(warning_message, DeprecationWarning, stacklevel=2)

    displayHTML(
        f"""
    <div style="background-color: #fff3cd; color: #856404; padding: 15px; border: 1px solid #ffeeba; border-radius: 5px; margin: 10px 0;">
        <h3 style="margin-top: 0;">⚠️ DEPRECATION WARNING</h3>
        <p>This notebook is deprecated and should not be used.</p>
        <p>Please update your workflows to use the new version at: <strong>trinity-product-pharmacockpit-databricks/ADF/Architecture/Silver/List Of Values/LOV_checks/LOV_new.py</strong></p>
    </div>
    """
    )


show_notebook_deprecation_warning()

# COMMAND ----------

# MAGIC %md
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

dbutils.widgets.text("schemaName", "mart")
dbutils.widgets.text("tableName", "False")
dbutils.widgets.text("countryList", "('RU')")
dbutils.widgets.text("periodDays", "False")
dbutils.widgets.text("source", "False")
dbutils.widgets.text("writeKey", "False")
dbutils.widgets.text("environment", "dev")

# assign variables for use with python
countryList = dbutils.widgets.get("countryList")
periodDays = dbutils.widgets.get("periodDays")
schemaName = dbutils.widgets.get(
    "schemaName"
).lower()  # schema and table names are all lower case in dictionary
tableName = dbutils.widgets.get("tableName").lower()
source = dbutils.widgets.get("source")
writeKey = dbutils.widgets.get("writeKey").lower()
env = dbutils.widgets.get("environment").upper()
environment = dbutils.widgets.get("environment").lower()

# COMMAND ----------

from ast import literal_eval


def leval(string):
    """Function that is used to convert string 'False' to python boolean variable False"""
    try:
        return literal_eval(string)
    except:
        return string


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

# prepare trinity names
trinitySchemaName = f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold"
trinityTableName = f"{schemaName}_{tableName}"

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
        "SHOW COLUMNS FROM  {}.{}".format(trinitySchemaName, trinityTableName)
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
# MAGIC ## Construct mapping dictionary with mappings from sql server
# MAGIC
# MAGIC Convert to rdd, use map reduce functions to create dictionaries for mapping

# COMMAND ----------

# function to merge dictionaries using map reduce


def merge_two_dicts(x, y):
    z = x.copy()  # start with x's keys and values
    z.update(y)  # modifies z with y's keys and values & returns None
    return z


# COMMAND ----------

# #get table mappings as spark df
# df1=spark.sql("select LOWER(tableName), LOWER(columnName), LOWER(columnValue), country, mapsTo FROM mappings")

# #convert to rdd (so we can use map reduce functions)
# rd1=df1.selectExpr("tableName", "columnName", "columnValue", "country", "mapsTo").rdd

# # for each table, lov_column, country combination made a dictionary of mappings
# rd2 = rd1.map(lambda x:((x[0], x[1], x[3]),{x[2]:x[4]})).reduceByKey(merge_two_dicts)

# # for each table, lov_colum merge dictionaries for each country into single dictionary
# target_df = rd2.map(lambda x:((x[0][1]),{x[0][2]:x[1]})).reduceByKey(merge_two_dicts)

# # # tableName and columnName in same column (as list), seperate them into seperate columns
# # target_df = rd3.map(lambda x:(x[0][0], x[0][1], x[1]))

# #convert to sql temporary view
# output=spark.createDataFrame(target_df)
# output.createOrReplaceTempView('stage')

# #convert all tablenames and column names to lower case
# spark.sql("""CREATE OR REPLACE TEMP VIEW lovDictionary AS
#               SELECT
#                   LOWER(_1) AS columnName,
#                   _2 AS mapping
#               FROM stage
#           """)
# spark.sql("CACHE TABLE lovDictionary")

# COMMAND ----------

spark.conf.set("spark.sql.mapKeyDedupPolicy", "LAST_WIN")
# Get table mappings as Spark DataFrame
df1 = spark.sql(
    """
    SELECT 
        LOWER(tableName) AS tableName, 
        LOWER(columnName) AS columnName, 
        LOWER(columnValue) AS columnValue, 
        country,
        source,
        mapsTo 
    FROM mappings
"""
)

# Create a dictionary of mappings for each table, column, and country combination
from pyspark.sql.functions import collect_list, map_from_entries, struct

# Get table mappings as Spark DataFrame
df1 = spark.sql(
    "SELECT LOWER(tableName) AS tableName, LOWER(columnName) AS columnName, LOWER(columnValue) AS columnValue, country, mapsTo, source FROM mappings"
)

# Create a dictionary column for each table, column, country, and source combination
df2 = df1.groupBy("tableName", "columnName", "country", "source").agg(
    map_from_entries(collect_list(struct("columnValue", "mapsTo"))).alias("mapping")
)

# Create a subquery to handle the inner aggregation
subquery = df2.groupBy("tableName", "columnName", "source").agg(
    map_from_entries(collect_list(struct("country", "mapping"))).alias(
        "country_mapping"
    )
)

# Merge dictionaries for each table, column, and source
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
        country_mapping AS mapping
    FROM stage
"""
)

spark.sql("CACHE TABLE lovDictionary")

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
    where_clauses = ["{}.{}".format(trinityTableName, clause) for clause in where]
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
    joinKeys = [trinityTableName + "." + col + " = SRC." + col for col in key]
    joinKey = " AND ".join(joinKeys)

else:
    keys = writeKey
    joinKey = trinityTableName + "." + writeKey + " = SRC." + writeKey

print(keys)
print(joinKey)

# COMMAND ----------

# determine source and target column names for each target mapping column
source_target = spark.sql(
    """SELECT DISTINCT sourceColumnName, columnName
                          FROM trinity_{}_domain_sales.sales_pharma_cockpit_gold.lov_unmappedlov
                          WHERE LOWER(columnName) IN ('{}')
                          AND LOWER(tableName) = '{}'
                          """.format(
        environment, "', '".join(columns), trinityTableName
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
            col, tableName
        )
    )


# create a query that joins dictionaries onto table and uses country and source value to access relevant target value in mapping dict to perform mapping
# save as temp view for merging

# null converted to strings ('NULL') for mappings, bools converted to TRUE and FALSE,  need to convert to string here also to access mapping
# columnQuery = ["{0}, {1}Dict[Source][country][(CASE WHEN {0} IS NULL THEN 'null' ELSE LOWER(STRING({0})) END)] AS new{1}".format(c[0], c[1]) for c in source_target]

source_target_map = {}
for c in source_target:
    if c[0] in source_target_map:
        source_target_map[c[0]].append(c[1])
    else:
        source_target_map[c[0]] = [c[1]]

# print(source_target_map)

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
FROM {5}.{0}
{2}
WHERE
{3}
)
""".format(
    trinityTableName, columnQuery, joinQuery, whereClause, keys, trinitySchemaName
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
# MAGIC --review output
# MAGIC -- SELECT * FROM mergeFinal

# COMMAND ----------

# MAGIC %md
# MAGIC ## Construct merge query to merge staged data into target

# COMMAND ----------

# update columns
update = ", ".join(
    ["{0}.{1} = SRC.new{1}".format(trinityTableName, col[1]) for col in source_target]
)

# clause to add to merge statement
if where == []:
    mergeAssist = ""
else:
    mergeAssist = "AND " + whereClause

# construct merge statement
merge_statement = """
MERGE INTO {4}.{0} 
USING mergeFinal AS SRC
ON {3} 
{1}
WHEN MATCHED THEN UPDATE SET
{2}
""".format(
    trinityTableName, mergeAssist, update, joinKey, trinitySchemaName
)

print(joinKey)

print(merge_statement)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Execute merge

# COMMAND ----------

# merge mappings into target
spark.sql(merge_statement)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Coalesce columns
# MAGIC - Using the table mapping.coalescelov, perform a coalesce operation on custom column selection.

# COMMAND ----------

server_name = "jdbc:sqlserver://sqls-trinity-{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment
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
        UPDATE {trinitySchemaName}.{trinityTableName}
        SET {combine_ops}
        {coalesceWhere}
    """

    print(query)
    # spark.sql(query)

# COMMAND ----------
