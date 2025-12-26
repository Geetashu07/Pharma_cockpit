# Databricks notebook source
# MAGIC %md
# MAGIC # Import

# COMMAND ----------

import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql import types as T

from pharmacy.config.env import ENVIRONMENT

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

layer = "config"
tables_pk_file_name = "config_tables_pk"

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text(
    "tables",
    "etl_landdata, etl_etl, etl_landrenamecolumn, etl_salesexconfigs, etl_salesextablelist, etl_sqlprocess, etl_adf_monitor",
    "Comma separated list of tables which require csv file, if left blank all tables in schema will be considered",
)

# COMMAND ----------

tables = (
    [table.strip() for table in dbutils.widgets.get("tables").split(",")]
    if dbutils.widgets.get("tables")
    else []
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def get_all_tables(base_files_dir_path):
    """When no tables are mentioned as input all the base files from config are considered and tables are created"""
    tables = [
        file_info.name.split(".")[0]
        for file_info in dbutils.fs.ls(base_files_dir_path)
        if file_info.name.split(".")[1] == "csv"
    ]
    return tables


def get_pks(tables, base_files_dir_path, tables_pk_file_name):
    """Get primary keys from config file"""
    pks = (
        spark.read.format("csv")
        .option("header", "true")
        .option("sep", "|")
        .option("multiline", "true")
        .load(f"{base_files_dir_path}/{tables_pk_file_name}.csv")
        .collect()
    )

    pk_dict = {
        row.table_name.strip(): [key.strip() for key in row.primary_key.split(",")]
        for row in pks
        if row.table_name in tables
    }
    return pk_dict


def get_dups(df, table, pk_dict):
    """Get duplicates from the base config file of table"""
    if table in pk_dict:
        dups_df = df.groupBy(*pk_dict[table]).count().filter("count > 1")
        return dups_df
    else:
        raise Exception(f"Table {table} not found in primary key dictionary.")


def cast_datatype(df, catalog, schema, table):
    """Cast the data type of the columns in the dataframe to the data type in the table"""

    if spark.catalog.tableExists(f"{catalog}.{schema}.{table}"):
        datatype_dict_from_table = {
            row.col_name: row.data_type
            for row in spark.sql(f"describe table {catalog}.{schema}.{table}")
            .select("col_name", "data_type")
            .collect()
        }

    df_cols = df.columns

    for col in df_cols:
        # In case the data type is array<string>, it first checks if the value present in csv is null
        # If yes, then an empty array is created, else splits and trims based on entries
        if datatype_dict_from_table[col] == "array<string>":
            df = df.withColumn(
                col,
                F.when(
                    df[col].isNull(), F.array()
                ).otherwise(  # Convert "null" back to []
                    F.split(df[col], ",")
                ),
            )
            df = df.withColumn(col, F.expr(f"transform({col}, x -> trim(x))"))

        else:
            df = df.withColumn(col, df[col].cast(datatype_dict_from_table[col]))

    return df


def create_tables_from_csv(catalog, schema, tables, base_files_dir_path):
    """Create tables from csv files"""

    # if tables are not mentioned in inout, all the csv files are considered to create table
    if not tables:
        tables = get_all_tables(base_files_dir_path)

    # gets the primary keys from config file
    pk_dict = get_pks(tables, base_files_dir_path, tables_pk_file_name)

    for table in tables:
        print("--------------------------------------------")
        print(f"Processing for table: {table}")

        # reads the cas file into pandas dataframe as pandas has versatile Parsing
        pandas_df = pd.read_csv(
            f"{base_files_dir_path}/{table}.csv",
            sep="|",
            escapechar="\\",
            dtype=str,
            keep_default_na=False,
            na_values=[""],
        )

        # spark dataframe is then created
        df = spark.createDataFrame(pandas_df)

        # trim spaces around all the entries
        df = df.select([F.trim(df[col]).alias(col) for col in df.columns])

        # dups are identified if any
        dups_df = get_dups(df, table, pk_dict)

        # If dups are identified, then the dups are printed. When they are not be ignored as specified by user, then an exception is raised
        if dups_df.count() > 0:
            print_statement = (
                f"{table}.csv has duplicates, please check the file:{dups_df.display()}"
            )
            raise Exception(print_statement)

        # based on the data types present in the underlying table, columns are casted
        df = cast_datatype(df, catalog, schema, table)

        # prints the count of new entries and previous entries present in table
        prev_count = spark.sql(
            f"select count(*) from {catalog}.{schema}.{table}"
        ).collect()[0][0]
        latest_count = df.count()

        print(f"Latest count {latest_count}, previous count {prev_count}")

        # schema difference if any is printed out
        schema_match_check = all(
            str(x) == str(y)
            for x, y in zip(
                df.schema, spark.table(f"{catalog}.{schema}.{table}").schema
            )
        )

        if not schema_match_check:
            print(f"Schema match : {schema_match_check}")
            print(f"New schema: {df.schema}")
            print(f"Old Schema: {spark.table(f'{catalog}.{schema}.{table}').schema}")

        # the difference between previous and latest data in tables is displayed
        print("New entries in table:")
        df.exceptAll(spark.table(f"{catalog}.{schema}.{table}")).orderBy(
            *pk_dict[table]
        ).display()

        print("Deleted entried in table:")
        (spark.table(f"{catalog}.{schema}.{table}")).exceptAll(df).orderBy(
            *pk_dict[table]
        ).display()

        df.write.format("delta").mode("overwrite").saveAsTable(
            f"{catalog}.{schema}.{table}"
        )

        print(f"Table {catalog}.{schema}.{table} created")


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

env = ENVIRONMENT

catalog = f"trinity_{env}_domain_sales"
schema = f"sales_pharma_cockpit_{layer}"

base_files_dir_path = f"/Volumes/trinity_{env}_domain_sales/sales_pharma_cockpit_{layer}/ev_trinity_{env}_dd_trinity_{env}_domain_sales_pharma_cockpit_{layer}/config_tables"

# COMMAND ----------

# MAGIC %md
# MAGIC # Create tables out of CSVs

# COMMAND ----------

create_tables_from_csv(catalog, schema, tables, base_files_dir_path)
