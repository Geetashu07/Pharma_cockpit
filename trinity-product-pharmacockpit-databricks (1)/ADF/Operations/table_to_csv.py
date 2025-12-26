# Databricks notebook source
# MAGIC %md
# MAGIC # Import

# COMMAND ----------

import csv

from pyspark.sql import functions as F

from pharmacy.config.env import ENVIRONMENT

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("schema", "sales_pharma_cockpit_raw")
dbutils.widgets.text(
    "tables",
    "",
    "Comma separated list of tables which require csv file, if left blank all tables in schema will be considered",
)
dbutils.widgets.text(
    "tables_to_be_excluded",
    "",
    "If there are a list of tables that should be excluded from processing include them here",
)
dbutils.widgets.text("destination_volume", "config", "Destination volume for csv files")
dbutils.widgets.text(
    "destination_folder_path",
    "/config_tables",
    "If left blank will be placed under config_tables",
)

# COMMAND ----------

schema = dbutils.widgets.get("schema")
tables = (
    [table.strip() for table in dbutils.widgets.get("tables").split(",")]
    if dbutils.widgets.get("tables")
    else []
)
tables_to_be_excluded = (
    [table.strip() for table in dbutils.widgets.get("tables_to_be_excluded").split(",")]
    if dbutils.widgets.get("tables_to_be_excluded")
    else []
)
destination_volume = dbutils.widgets.get("destination_volume")
destination_folder_path = dbutils.widgets.get("destination_folder_path")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def get_all_tables(catalog, schema):
    """If no tables are specified, get all tables in schema"""
    get_all_tables_query = f"""SELECT table_name
        FROM {catalog}.information_schema.tables
        WHERE table_schema = '{schema}' AND table_type != 'VIEW'
        """
    tables = [
        row.table_name
        for row in spark.sql(get_all_tables_query).collect()
        if row.table_name not in tables_to_be_excluded
    ]
    return tables


def create_csv_files(catalog, schema, tables, destination_path):
    """Create csv files for the specified tables in the specified schema"""

    if not tables:
        tables = get_all_tables(catalog, schema)

    print(
        f"""Creating csv files for tables {tables} \nin catalog: {catalog}, \nschema: {schema} \nFiles will be placed in {destination_path}"""
    )

    for table in tables:
        # reads data from table
        df = spark.table(f"{catalog}.{schema}.{table}")
        print("--------------------------------------------")
        print(f"Count of rows in table: {df.count()}")

        # preseve columns to select the same order before writing into table
        cols = df.columns

        # Get data type of each column
        datatype_dict = {
            row.col_name: row.data_type
            for row in spark.sql(f"describe table {catalog}.{schema}.{table}")
            .select("col_name", "data_type")
            .collect()
        }

        for col_name in datatype_dict:
            if datatype_dict[col_name] == "array<string>":
                df = df.withColumn(
                    col_name,
                    F.when(
                        (F.size(F.col(col_name)) == 0),
                        F.lit(""),  # Write "" if the array is empty or null
                    ).otherwise(
                        F.concat_ws(",", col_name)  # Join array elements with commas
                    ),
                )

        pandas_df = df.toPandas()

        print(f"final count of rows in df: {pandas_df.shape[0]}")

        pandas_df.to_csv(
            f"{destination_path}/{table}.csv",
            index=False,
            sep="|",
            quoting=csv.QUOTE_NONE,
            escapechar="\\",
        )

        print(f"Created csv file for {table}")


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

env = ENVIRONMENT

catalog = f"trinity_{env}_domain_sales"

destination_path = f"/Volumes/trinity_{env}_domain_sales/sales_pharma_cockpit_{destination_volume}/ev_trinity_{env}_dd_trinity_{env}_domain_sales_pharma_cockpit_{destination_volume}/{destination_folder_path}"

# COMMAND ----------

# MAGIC %md
# MAGIC # Create CSVs out of tables

# COMMAND ----------

create_csv_files(catalog, schema, tables, destination_path)
