# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from ast import literal_eval

# Set up variables
from distutils.util import strtobool

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

spark.sql("SET spark.sql.shuffle.partitions = {}".format(sc.defaultParallelism))

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("Database", "")
dbutils.widgets.text("Table", "")
dbutils.widgets.text("IsPartitioned", "")
dbutils.widgets.text("PartitionList", "")
dbutils.widgets.text("PartitionColumn", "PartitionCode")
dbutils.widgets.text("TimestampsTable", "mart_d2h_timestamps")
dbutils.widgets.text("MountPoint", "dbfs:/mnt/salesexecfsdlg2/mart")
dbutils.widgets.text("PartitionTable", "mart_partitions")
dbutils.widgets.text("Environment", "dev")

isPart = bool(strtobool(dbutils.widgets.get("IsPartitioned")))
partList = literal_eval(dbutils.widgets.get("PartitionList"))
partCol = dbutils.widgets.get("PartitionColumn")
timestampsTable = dbutils.widgets.get("TimestampsTable")
mountPoint = dbutils.widgets.get("MountPoint")
partitionTable = dbutils.widgets.get("PartitionTable")
database = dbutils.widgets.get("Database").lower()
views_database = "vw_" + database
table = dbutils.widgets.get("Table").lower()
isAppendUsed = 0
environment = dbutils.widgets.get("Environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions
# MAGIC ```
# MAGIC convListToString     : Function creates a tuple from a list. Output is like "('02AE','02OM','02SA')"
# MAGIC
# MAGIC listpartCols         : Function converts value in 'PartitionColumn' widget to a list, i.e ['PartitionColumn1', 'PartitionColumn2'...]
# MAGIC
# MAGIC checkIfPartColExists : Function to check if PartitionColumn widget exists in schema
# MAGIC
# MAGIC getPartFlags         : Function to check if country, source, both of the two or none of the two are present in schema
# MAGIC                        Returns a tuple of format => (True if is partitioned by 'Country' else False
# MAGIC                                                      , True if is Partitioned by 'Source' else False
# MAGIC                                                      , <1st partitoning column name>
# MAGIC                                                      , <2nd partitioning column name>)
# MAGIC
# MAGIC Diff                 : Function returns a list with uncommon elements between 2 lists.
# MAGIC ```

# COMMAND ----------

# def path_creator():
#   cluster_name = spark.conf.get("spark.databricks.clusterUsageTags.clusterName")
#   if 'feature' in cluster_name:
#     initials=cluster_name[24:26]
#     path=f'dbfs:/mnt/salesexecfsdlg2/dev_cluster_{initials}/mart'
#   else:
#     path='dbfs:/mnt/salesexecfsdlg2/mart'
#   return path

# COMMAND ----------


def convListToString(list_to_convert):
    """Function creates a tuple from a list. Output is like "('02AE','02OM','02SA')" """
    if len(list_to_convert) > 0:
        parsed = (
            "('"
            + ("','").join(list_to_convert).replace("[", "").replace("]", "")
            + "')"
        )
    else:
        parsed = ""
    return parsed


def listpartCols(src_df_cols):
    """Function converts value in 'PartitionColumn' widget to a list, i.e ['PartitionColumn1', 'PartitionColumn2'...]"""
    col_list = [x.lower() for x in src_df_cols]
    lop = []
    if partCol.lower() not in col_list:
        pass
    else:
        lop = [partCol]
    return lop


def checkIfPartColExists(Schema):
    """Function to check if PartitionColumn widget exists in schema"""
    if (
        destSchema.lower().find(f"StructField('{partCol}', StringType".lower()) < 0
    ) and (isPart == True):
        return False
    else:
        return True


def getPartFlags(Schema):
    """Function to check if country, source, both of the two or none of the two are present in schema
    Returns a tuple of format => (True if is partitioned by 'Country' else False
                                  , True if is Partitioned by 'Source' else False
                                  , <1st partitoning column name>
                                  , <2nd partitioning column name>)
    """
    if (Schema.lower().find("StructField('Country', StringType".lower()) < 0) or (
        isPart == False
    ):
        return (False, False, None, None)

    else:
        if Schema.lower().find("StructField('Source', StringType".lower()) < 0:
            return (True, False, "Country", None)

        else:
            return (
                True,
                True,
                "Country",
                "Source",
            )  # isPartitioned by 'Country', isPartitioned by 'Source', 1st part column, 2nd part column


def Diff(li1, li2):
    """Function returns a list with uncommon elements between 2 lists."""
    li_dif = [i for i in li1 + li2 if i not in li1 or i not in li2]
    return li_dif


# COMMAND ----------

# MAGIC %md
# MAGIC The below function performs the following steps:
# MAGIC * creates Partition Clause if PartitionColumn widget is present in src_df_cols
# MAGIC * Remove table if exists in database
# MAGIC * Create a new delta table (partitioned table if PartitionColumn widget is present in src_df_cols) and insert data from views_database.table
# MAGIC * Delete insert record in "timestampsTable" table where dbs_schema_name ='{database}' and dbs_tbl_name ='{table}

# COMMAND ----------


def persist_table(database, table, src_df_cols, hash_col_list):
    # Creating Partition Clause if PartitionColumn widget is present in database.table.columns
    lop = listpartCols(src_df_cols)
    if len(lop) > 0:
        partition_clause = "PARTITIONED BY ({partition_cols})".format(
            partition_cols=",".join(lop)
        )
    else:
        partition_clause = ""

    # Remove table if exists in database - should it be commented
    # location = f"{mountPoint}/{database}/{table}"
    # try:
    #   if (len(database)>0) and (len(table) >0):
    #     dbutils.fs.rm(location, recurse = True)    #If table is an un-managed table, this will delete the saved data in delta
    # except:
    #     pass
    spark.sql(
        f"DROP TABLE IF EXISTS trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
    )

    # Create a new delta table (partitioned table if PartitionColumn widget is present in src_df_cols) and insert data from views_database.table
    spark.sql(
        f"""
            CREATE TABLE trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}
            USING DELTA
            {partition_clause}
            AS SELECT *, md5(concat_ws('',{hash_col_list})) as hash_record 
               FROM  trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{views_database}_{table}
            """
    )

    # Delete insert record in "timestampsTable" table where dbs_schema_name ='{database}' and dbs_tbl_name ='{table}
    spark.sql(
        f"""DELETE FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{timestampsTable} 
                WHERE dbs_schema_name ='{database}' and dbs_tbl_name ='{table}'
             """
    )

    spark.sql(
        f"""INSERT INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{timestampsTable} 
                    (SELECT cast('{database}' as STRING) 
                            ,cast('{table}' as STRING)
                            , p.{partCol}
                            , cast(NULL as STRING)
                            , cast(NULL as STRING) 
                     FROM {partitionTable} as p
                     )
             """
    )
    return 1


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

mountPoint = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_raw/ev_trinity_dev_dd_trinity_{environment}_domain_sales_pharma_cockpit_raw/"

tblList = [
    x.lower()
    for x in spark.sql(
        f"SHOW TABLES IN trinity_{environment}_domain_sales.sales_pharma_cockpit_gold"
    )
    .filter("tableName NOT LIKE 'vw_%'")
    .toPandas()["tableName"]
]  # list of table names present in a database
viewList = [
    x.lower()
    for x in spark.sql(
        f"SHOW TABLES IN trinity_{environment}_domain_sales.sales_pharma_cockpit_gold"
    )
    .filter("tableName LIKE 'vw_%'")
    .toPandas()["tableName"]
]
dbList = set(["_".join(x.split("_")[:2]) for x in viewList])
dbList = list(dbList)  # List of databases

# Validate schema of a source.

if views_database not in dbList:
    dbutils.notebook.exit(
        f"Source view schema '{views_database}' doesn't exist. UpdateGoldData will not be performed."
    )

# viewList = [x.lower() for x in sqlContext.tableNames(views_database)]

if "vw_" + database + "_" + table not in viewList:
    raise Exception(
        f"Source view table vw_{database}_{table} doesn't exist. UpdateGoldData will not be performed."
    )

src_df_cols = spark.table(
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{views_database}_{table}"
).columns
hash_col_list = ",".join(
    [
        "nvl(cast(" + x + " as STRING),concat('Unknown_',cast(" + x + " as STRING)))"
        for x in src_df_cols
        if x.lower() not in ("etldate", "hash_record")
    ]
)

src_df = spark.sql(
    f"SELECT *, md5(concat_ws('',{hash_col_list})) as hash_record FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{views_database}_{table}"
)  # This will generate a dataframe with
# all columns in {views_database}.
# {table} + hash code of (column names /
# Unknown_{column_names})

# COMMAND ----------

# MAGIC %md
# MAGIC # Update Gold Tables

# COMMAND ----------

# Verifying below if read was successful
try:
    src_df.limit(0).collect()

except Exception as e:
    print(str(e))
    raise Exception(
        f"Object {views_database}_{table} has invalid schema or cannot be read fron."
    )

# Check if destination table exists and is not a view else create table.
# If the table exists but is a view then stop execution.
if database + "_" + table in tblList:
    dest_df = spark.table(
        f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
    )
    print("Destination table read successfully")
    print("here1")

else:
    # If table does not exists, save views_database.table to database.table with an addition hash_record column
    persist_table(database, table, src_df_cols, hash_col_list)
    print("Persisted source data to destination table")

    dest_df = spark.table(
        f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}.{table}"
    )
    print("Destination table read successfully")
    print("here2")


if table in viewList:
    # Checking if a destination is a view, if yes - the process stops
    try:
        spark.sql(f"Select * from {database}.{table}").limit(0).collect()
        dbutils.notebook.exit(
            "Destination table is a view. UpdateGoldData will not be performed."
        )
    except Exception as e:
        raise Exception(
            f"Object {database}.{table} is a view and it has invalid schema or cannot be read from."
        )


# COMMAND ----------

# Write source to destination if schema is different
# srcSchema will hold 'DataFrame[<column name 1>:<column type 1>,<column name 2>:<column type 2>...]'
srcSchema = str(src_df)

destSchema = str(dest_df)

# If schema of source and destination does not match then overwrite source table to destination
if srcSchema != destSchema:
    print("here3")
    lop = listpartCols(src_df_cols)
    if len(lop) == 0:
        src_df.write.format("delta").mode("overwrite").option(
            "overwriteSchema", "true"
        ).saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here4")
    else:
        src_df.write.format("delta").mode("overwrite").option(
            "overwriteSchema", "true"
        ).partitionBy(lop).saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here5")
    dest_df = spark.table(
        f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
    )
destSchema = str(dest_df.schema)
print("here6")
# Get metadata about detination table

isPartCountry, isPartSource, partCol1, partCol2 = getPartFlags(destSchema)

# COMMAND ----------

# If IsPartitioned = True, check if PartitionColumn is present in destination table else raise error
# if PartitionColumn is present in destination table, check if country column is in partition table else raise error
# if country column is in partition table, check if source column is in partition table and len of partitions is 4 else raise error

if isPart:
    if checkIfPartColExists(destSchema) == True:
        if isPartCountry:
            if isPartSource and len(max(partList, key=len)) != 4:
                print(
                    f"Wrong maximum length of partitions in a table partitioned by 'Country' and 'Source'({len(max(partList, key=len))} caharcter(s)). The operation will finish."
                )
                raise Exception(
                    f"Wrong maximum length of partitions in a table partitioned by 'Country' and 'Source'({len(max(partList, key=len))} caharcter(s)). The operation will finish."
                )
        else:
            print(
                "No column 'Country' in a partitioned table. The operation will finish."
            )
            raise Exception(
                "No column 'Country' in a partitioned table. The operation will finish."
            )
    else:
        print("No partition column in a partitioned table. The operation will finish.")
        raise Exception(
            "No partition column in a partitioned table. The operation will finish."
        )

# Write source to desitination
if not partList:  # if no partition was put into PartList
    lop = listpartCols(src_df_cols)
    if len(lop) == 0:
        src_df.write.format("delta").mode("overwrite").saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here7")
    else:
        src_df.write.format("delta").mode("overwrite").partitionBy(lop).saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here8")


else:  # overwriting only partitions from PartList
    print("overwriting only partitions from PartList")
    partList_string = convListToString(partList)
    dest_partitions_list = [
        x[0]
        for x in dest_df.select(partCol)
        .filter(f"{partCol} in {partList_string}")
        .dropDuplicates()
        .collect()
    ]
    new_src_partitions_list = Diff(partList, dest_partitions_list)
    new_src_partitions_string = convListToString(new_src_partitions_list)
    print("here9")

    if len(new_src_partitions_list) > 0:
        src_df.filter(f"{partCol} in {new_src_partitions_string}").write.format(
            "delta"
        ).mode("append").saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here10")

    if len(dest_partitions_list) > 0:
        dest_partitions_string = convListToString(dest_partitions_list)
        src_df.filter(f"{partCol} in {dest_partitions_string}").write.format(
            "delta"
        ).mode("overwrite").option(
            "replaceWhere", f"{partCol} IN {dest_partitions_string}"
        ).saveAsTable(
            f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{database}_{table}"
        )
        print("here11")


# COMMAND ----------

# Updating TimestampsTable after overwriting for possible incremental expoort (CDC)

if not partList:  # case when no partition was mentioned in PartList
    spark.sql(
        f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{timestampsTable} AS TGT 
                USING (SELECT cast('{database}' as STRING) 
                             ,cast('{table}' as STRING)
                             , p.{partCol}
                             , cast(NULL as STRING)
                             , cast(NULL as STRING) 
                        FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{partitionTable} as p
                        ) AS SRC 
                 ON TGT.dbs_schema_name = '{database}' 
                 and TGT.dbs_tbl_name = '{table}' 
                 and TGT.{partCol}=SRC.{partCol}
                 
                 WHEN NOT MATCHED THEN
                 
                 INSERT (dbs_schema_name
                        ,dbs_tbl_name
                        ,{partCol}
                        ,PenultimateRunTimeStamp
                        ,LastRunTimeStamp
                        )
                 VALUES (cast('{database}' as STRING) 
                        ,cast('{table}' as STRING)
                        , SRC.{partCol}
                        , cast(NULL as STRING)
                        , cast(NULL as STRING)
                        )"""
    )
else:  # case when we only partitions form PartList were updated.
    spark.sql(
        f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{timestampsTable}  AS TGT 
                USING (SELECT cast('{database}' as STRING) 
                             ,cast('{table}' as STRING)
                             , p.{partCol}
                             , cast(NULL as STRING)
                             , cast(NULL as STRING) 
                       FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{partitionTable} as p 
                       WHERE p.{partCol} in {partList_string} 
                       ) AS SRC 
                ON TGT.dbs_schema_name = '{database}' 
                and TGT.dbs_tbl_name = '{table}' 
                and TGT.{partCol} = SRC.{partCol} 
                and TGT.{partCol} in {partList_string}
                
                WHEN NOT MATCHED THEN
                
                INSERT (dbs_schema_name
                       ,dbs_tbl_name
                       ,{partCol}
                       ,PenultimateRunTimeStamp
                       ,LastRunTimeStamp
                       )
                VALUES (cast('{database}' as STRING) 
                      , cast('{table}' as STRING)
                      , SRC.{partCol}
                      , cast(NULL as STRING)
                      , cast(NULL as STRING)
                       )"""
    )
