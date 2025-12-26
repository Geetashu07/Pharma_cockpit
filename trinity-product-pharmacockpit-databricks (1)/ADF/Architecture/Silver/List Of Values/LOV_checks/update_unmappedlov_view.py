# Databricks notebook source
# MAGIC %md
# MAGIC # About the notebook
# MAGIC
# MAGIC ### Run this notebook when there is any schema change related to a mapping column (source or target)
# MAGIC ##### (Just hit run all and wait for it to complete)
# MAGIC
# MAGIC This notebook will create a view of all the values that need to be mapped in the mart database.
# MAGIC
# MAGIC Mapping source and target columns are determined as follows:
# MAGIC - The table customLov in power app sql server describes table, source and target columns for custom mappings
# MAGIC - Any column name ending '_LOV' in mart schema maps to the same named column (without the '_LOV').
# MAGIC - Target columns must be unique, where there is clash custom mappings take precedent over name convention mappings.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "", "")

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def show_create_table(table_name, get=False):
    """Prints a create table statement to console.

    Prints a create table statement to console without any abbreviation.
    Can also return create table statement as string

    Args:
      table_name (string): table to return create table statement for.
      get (bool): if True, return the create table statement as a string"""

    statement = spark.sql("SHOW CREATE TABLE {}".format(table_name)).collect()[0][
        "createtab_stmt"
    ]
    print(statement)

    if get:
        return statement


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# database
db_list = ["mart"]

# empty list used to store sql statements that will all be unioned together
query_list = []

# empty list for collecting target columns of custom mappingss
custom_mapping_list = []

schema = "sales_pharma_cockpit_gold"
platform = "trinity_{}_domain_sales".format(environment)

# COMMAND ----------

# source custom mappings from power app sql server
server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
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
        .option("query", "SELECT * FROM mapping.customLov_2 WITH (NOLOCK) ")
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)


collection.createOrReplaceTempView("customLov")

# COMMAND ----------

# add custom mappings that do not follow the lov naming convention
for row in spark.sql("SELECT * FROM customLov").collect():
    query = """
            SELECT '{0}' AS tableName,
            '{1}' AS sourceColumnName,
            '{2}' AS columnName,
            CASE WHEN {1} IS NOT NULL THEN CAST({1} AS STRING) ELSE 'NULL' END AS unmappedCategory,
            '{3}' as impact,
            COUNT(CASE WHEN {1} IS NOT NULL THEN CAST({1} AS STRING) ELSE 'NULL' END) AS unmappedCount, 
            country,
            Source
            FROM {5}.{6}.{4}_{0}
            WHERE country IS NOT NULL
            GROUP BY {1}, country,Source
            """.format(
        row["tableName"],
        row["sourceColumnName"],
        row["targetColumnName"],
        "ignore",
        row["schemaName"],
        platform,
        schema,
    )

    query_list.append(query)
    custom_mapping_list.append(
        ["mart_" + row["tableName"].lower(), row["targetColumnName"].lower()]
    )

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE customlov

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Queries

# COMMAND ----------

# make list of all tables in db

lov = []

for db in db_list:
    df_tables_db = spark.sql(
        f"SHOW TABLES FROM trinity_{environment}_domain_sales.{schema}"
    )
    df_tables = (
        df_tables_db.filter(df_tables_db.tableName.startswith(db))
        .drop("database")
        .drop("IsTemporary")
    )
    tables = df_tables.collect()

    for table in tables:
        if "View Text" in [
            i.col_name
            for i in spark.sql(
                "DESCRIBE EXTENDED {}.{}.{}".format(platform, schema, table.tableName)
            ).collect()
        ]:
            table_type = "view"
        else:
            table_type = "table"

            # list of columns in table
            columns_in_table = [
                i.col_name
                for i in spark.sql(
                    "SHOW COLUMNS FROM {}.{}.{}".format(
                        platform, schema, table.tableName
                    )
                ).collect()
            ]

            for column in columns_in_table:
                # lov column that is not in custom mappings
                if ("_LOV" in column) and (
                    [table.tableName.lower(), column.rstrip("_LOV").lower()]
                    not in custom_mapping_list
                ):
                    lov += [
                        [
                            schema,
                            table.tableName,
                            table.tableName.replace(f"{db}_", ""),
                            column,
                            table_type,
                        ]
                    ]


# dataframe of all lov columns that are not views and not in custom mappings
lov_df = pd.DataFrame(lov)
lov_df.columns = ["db", "table_w_db", "table_wo_db", "column", "table_type"]

# COMMAND ----------

for db, table_w_db, table_wo_db, column, table_type in zip(
    lov_df["db"],
    lov_df["table_w_db"],
    lov_df["table_wo_db"],
    lov_df["column"],
    lov_df["table_type"],
):
    query = """
  SELECT '{5}' AS tableName,
  '{1}_LOV' AS sourceColumnName,
  '{1}' AS columnName,
  CASE WHEN {1}_LOV IS NOT NULL THEN CAST({1}_LOV AS STRING) ELSE 'NULL' END AS unmappedCategory,
   '{2}' as impact,
   COUNT(CASE WHEN {1}_LOV IS NOT NULL THEN CAST({1}_LOV AS STRING) ELSE 'NULL' END) AS unmappedCount, 
   country,
   Source
   FROM {4}.{3}.{0}
   WHERE country IS NOT NULL
   GROUP BY {1}_LOV, country, Source
  """.format(
        table_w_db, column.replace("_LOV", ""), "ignore", schema, platform, table_wo_db
    )

    query_list.append(query)

# COMMAND ----------

# MAGIC %md
# MAGIC # Update View

# COMMAND ----------

unionQ = " UNION ALL ".join(query_list)

# review results before replacing view if desired
# qResult = spark.sql(unionQ)
# qResult.createOrReplaceTempView('result')

comment = "This view is created programmtically using the databricks notebook update_unmappedlov_view"

spark.sql(
    'CREATE OR REPLACE VIEW {0}.sales_pharma_cockpit_gold.lov_unmappedLOV COMMENT "{1}" AS '.format(
        platform, comment
    )
    + unionQ
)

# COMMAND ----------

show_create_table("{}.sales_pharma_cockpit_gold.lov_unmappedlov".format(platform))
