# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebok
# MAGIC ### Instruction
# MAGIC The notebook copies data from a Databricks table or view to SQL Server. A method picked for transferring data is straightforward - it takes data from a source as it is and it overwrites target data in the given table. If a table does not exist, it will create a new one.
# MAGIC If a table or view contains 'LastModifiedDate', it will be used for filtering purposes - notebook will fetch last 25 months.
# MAGIC Parameters to provide:
# MAGIC * SourceDatabase - Databricks database name
# MAGIC * TableName - Databricks and SQL Server table name; table name remains the same for source and target table
# MAGIC * TargetDatabase - SQL Server database name
# MAGIC * TargetSchema - SQL Server schema name

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from datetime import datetime

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("TableName", "masterdataapp_execrelatedproduct")
dbutils.widgets.text("SourceDatabase", "lov")
dbutils.widgets.text("TargetDatabase", "rbsalesexecpowerapps01")
dbutils.widgets.text("TargetSchema", "mapping")
dbutils.widgets.text("Environment", "dev")

table_name = dbutils.widgets.get("TableName")
source_database = dbutils.widgets.get("SourceDatabase")
target_database = dbutils.widgets.get("TargetDatabase")
target_schema = dbutils.widgets.get("TargetSchema")
environment = dbutils.widgets.get("Environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def log_info(message):
    """The function prints log info with a timestamp."""
    log_datetime = datetime.now()
    datetime_formatted = log_datetime.strftime("%Y-%m-%d %H:%M:%S")
    message_formatted = f"[{datetime_formatted}] {message}"
    print(message_formatted)


def check_df_if_contains_LastModifiedDate(src_db, src_table):
    """The function check if a table or a view contains LastModifiedDate attribute."""
    desc_query = f"describe table trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{src_db}_{src_table}"
    desc_df = spark.sql(desc_query)
    if desc_df.filter(desc_df.col_name.contains("LastModifiedDate")).count() > 0:
        return True
    else:
        return False


def fetch_data_to_be_written(src_db, src_table):
    """The function fetched data from a table or a view and it filters it by LastModifiedData, if exists."""
    if check_df_if_contains_LastModifiedDate(src_db, src_table):
        query = f"SELECT * FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{src_db}_{src_table} WHERE COALESCE(LastModifiedDate, CURRENT_TIMESTAMP) >= DATEADD(MONTH, -25, CURRENT_TIMESTAMP())"
        # df = spark.sql(query)
        # df = df.drop(df.LastModifiedDate)  -- cannot be dropped as mapping.cycle contains LastModifiedDate on SQL Server
    else:
        query = f"SELECT * FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.{src_db}_{src_table}"
    df = spark.sql(query)
    return df


def write_to_sql(
    option_url, option_username, option_password, table_schema, table_name, table_df
):
    """The function writes data to a SQL Server table."""
    target_schema_and_tablename = f"{table_schema}.{table_name}"
    try:
        table_df.write.format("jdbc").mode("overwrite").option(
            "url", option_url
        ).option("dbtable", target_schema_and_tablename).option(
            "user", option_username
        ).option(
            "password", option_password
        ).option(
            "driver", "com.microsoft.sqlserver.jdbc.SQLServerDriver"
        ).save()
    except ValueError as error:
        print("Connector write failed", error)


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# initial parameters
server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
)
database_name = target_database
url = server_name + ";" + "databaseName=" + database_name + ";"
username = "powerapps_user"
password = dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

log_info("Creating a dataframe of a dataset to be transferred to SQL Server database.")
df_data_to_be_written = fetch_data_to_be_written(source_database, table_name)
rows_to_transfer = df_data_to_be_written.count()
log_info(f"Number of rows: {rows_to_transfer}.")

if rows_to_transfer > 0:
    log_info("Writing to SQL Server database started.")
    write_to_sql(
        url, username, password, target_schema, table_name, df_data_to_be_written
    )
    log_info("Writing to SQL Server database finished.")
else:
    log_info("No data to be transferred.")
