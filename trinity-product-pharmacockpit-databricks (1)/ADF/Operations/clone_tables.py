# Databricks notebook source
# MAGIC %md
# MAGIC ## Imports

# COMMAND ----------

from delta.tables import DeltaTable

from pharmacy.config.env import ENVIRONMENT

# COMMAND ----------

# MAGIC %md
# MAGIC ## Widgets

# COMMAND ----------

dbutils.widgets.text("source_schema", "", "Schema containing tables to be cloned")
dbutils.widgets.text("tables_to_clone", "", "If left blank, all tables would be cloned")
dbutils.widgets.text(
    "destination_schema", "", "Schema to where clones tables are to be placed"
)
dbutils.widgets.dropdown("clone_type", "deep", ["deep", "shallow"])
dbutils.widgets.text(
    "clone_name_prefix",
    "",
    "If left blank, the table name would be used as the clone name",
)
dbutils.widgets.text(
    "clone_name_suffix",
    "",
    "If left blank, the table name would be used as the clone name",
)
dbutils.widgets.dropdown(
    "replace_if_exists",
    "False",
    ["True", "False"],
    "Whether to replace the destination table if it exists",
)

# COMMAND ----------

source_schema = dbutils.widgets.get("source_schema")
tables_to_clone = (
    [table.strip() for table in dbutils.widgets.get("tables_to_clone").split(",")]
    if dbutils.widgets.get("tables_to_clone")
    else []
)
destination_schema = dbutils.widgets.get("destination_schema")
clone_type = dbutils.widgets.get("clone_type")
clone_name_prefix = dbutils.widgets.get("clone_name_prefix")
clone_name_suffix = dbutils.widgets.get("clone_name_suffix")
replace_if_exists = dbutils.widgets.get("replace_if_exists") == "True"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Variables

# COMMAND ----------

env = ENVIRONMENT

catalog = f"trinity_{env}_domain_sales"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Functions

# COMMAND ----------


def clone_tables(
    env,
    catalog,
    source_schema,
    destination_schema,
    tables_to_clone,
    clone_type,
    replace_if_exists,
):
    """Clones tables from source_schema to destination_schema."""

    # if no user input for tables to close, select all the tables from sorce schema to clone
    if not tables_to_clone:
        get_all_tables_query = f"""SELECT table_name
            FROM {catalog}.information_schema.tables
            where table_schema = '{source_schema}' and table_type != 'VIEW'
            """

        tables_to_clone = [
            row.table_name for row in spark.sql(get_all_tables_query).collect()
        ]

    for table in tables_to_clone:
        # get the table
        deltaTable = DeltaTable.forName(spark, f"{catalog}.{source_schema}.{table}")

        # if any prefix/suffix is needed for the cloned table, add it to the cloned table
        destination_table = table
        if clone_name_prefix:
            destination_table = f"{clone_name_prefix}_{table}"
        if clone_name_suffix:
            destination_table = f"{destination_table}_{clone_name_suffix}"

        # clone based on user inouts
        deltaTable.clone(
            target=f"{catalog}.{destination_schema}.{destination_table}",
            isShallow=clone_type == "shallow",
            replace=replace_if_exists,
        )

        print(
            f"{catalog}.{destination_schema}.{destination_table} {clone_type} cloned from {catalog}.{source_schema}.{table}"
        )


# COMMAND ----------

# MAGIC %md
# MAGIC ## Clone Tables

# COMMAND ----------

clone_tables(
    env,
    catalog,
    source_schema,
    destination_schema,
    tables_to_clone,
    clone_type,
    replace_if_exists,
)
