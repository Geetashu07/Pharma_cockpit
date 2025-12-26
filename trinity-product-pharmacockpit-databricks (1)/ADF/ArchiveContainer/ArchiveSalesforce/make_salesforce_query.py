# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ## Make salesforce query
# MAGIC
# MAGIC This notebook will create sql queries and other metadata required to make a query based data extraction using an Azure Data Factor copy operation.
# MAGIC
# MAGIC #### Configuring copy activites
# MAGIC Copy activites are configured in the table config.salesforce_staging:
# MAGIC - Source: The salesforce instance to copy from (a string of users choosing that corresponds to a source string chosen in the credentials look up configuration table).
# MAGIC - Columns: Column names seperated by semi colons (can use * if supported by query engine).
# MAGIC - Table: Name of data object to query
# MAGIC - Destination: File path for copy activity sink (framework will append month and data subfolders)
# MAGIC - Filters: A where clause to add to query
# MAGIC - CountryCol: Country column of source data (will filter county using countries widget). If null apply no filter on country.
# MAGIC - CDCCol: Column used to orchestrate change data capture, to be used in conjunction with LastRead time to get data since last read. If null apply to CDC filter, full snapshot every time.
# MAGIC - AddDataMetadata: Boolean, if true add timestamp of copy actvity to query. (Provided as a feature because some data objects would not allow adding date metadata to extraction query)
# MAGIC - LastRead: Timestamp, time of last copy actvity. Updated after every pipeline run using run logs. Provide arbitraty very old date when adding new process to config table.

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime
import json

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source", "")
source = dbutils.widgets.get("source")

dbutils.widgets.text("countries", "")
countries = dbutils.widgets.get("countries")

dbutils.widgets.text("environment", "dev")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def create_query(column_list, table, where_list):
    columns = ", ".join(column_list)
    if where_list:
        where_clause = " WHERE " + " AND ".join(where_list)
    else:
        where_clause = ""

    query = f"""SELECT {columns} FROM {table} {where_clause}"""

    return query


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# get configs for source as list of dictionaries
df = spark.sql(
    f"SELECT * FROM trinity_{environment}_domain_sales.sales_pharma_cockpit_config.config_salesforce_staging WHERE source ='{source}'"
).toPandas()
configs = df.to_dict("records")

time_stamp = str(datetime.datetime.now())
time_string = datetime.datetime.now().strftime("%Y%m%d%H%M")
time_string_SF = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S") + "Z"
month = time_string[:6]
date = time_string[:8]

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Queries

# COMMAND ----------


# for each query to execute
for config_index in range(len(configs)):
    # create list of columns
    columns = configs[config_index]["Columns"].split(";")
    # append date subfolders to destination
    configs[config_index]["TargetFolder"] = (
        configs[config_index]["Destination"] + f"/month_id={month}/date_id={date}"
    )
    configs[config_index]["FileName"] = (
        "RB_"
        + configs[config_index]["Table"]
        + "_"
        + configs[config_index]["Source"]
        + f"_{time_string}.parquet"
    )

    configs[config_index]["date_inserted"] = time_string_SF
    configs[config_index]["month_id"] = month
    configs[config_index]["date_id"] = date
    table = configs[config_index]["Table"]

    # create list of where clauses
    where = []
    # if filters provided add them to where clause list
    if configs[config_index]["Filters"]:
        where.append(configs[config_index]["Filters"])
    # if countryCol filter option used add country filter to where clause lists
    if configs[config_index]["CountryCol"]:
        country_col = configs[config_index]["CountryCol"]
        where.append(f"(({country_col} IN {countries}) OR ({country_col} = null)) ")
    # if change data capture add time where clause to where clause list
    if configs[config_index]["CDCCol"]:
        cdc_col = configs[config_index]["CDCCol"]
        last_read = configs[config_index]["LastRead"]
        last_read_SF = datetime.datetime.strftime(last_read, "%Y-%m-%dT%H:%M:%S") + "Z"
        where.append(f"{cdc_col} >= {last_read_SF}")
    # if where list is empty then set where to False
    if where == []:
        where = False

    # Create query
    configs[config_index]["Query"] = create_query(
        column_list=columns, table=table, where_list=where
    )

    # delete any keys that could have non string values (not compatiable with adf)
    del configs[config_index]["Filters"]
    del configs[config_index]["CountryCol"]
    del configs[config_index]["CDCCol"]
    del configs[config_index]["AddDateMetadata"]
    del configs[config_index]["LastRead"]


# COMMAND ----------


configs_json = json.dumps(configs)

# COMMAND ----------

# MAGIC %md
# MAGIC # Exit Notebook

# COMMAND ----------

dbutils.notebook.exit(configs_json)
