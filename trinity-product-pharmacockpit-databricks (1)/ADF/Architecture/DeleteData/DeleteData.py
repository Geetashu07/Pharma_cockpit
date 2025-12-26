# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC ###Deletes data from Mart Schema
# MAGIC 1. This notebook is used to delete data for specified countries and sources from mart Schema tables while doing a full reload
# MAGIC 2. The countries parameter should be provided in the format : ('MX','US','CA')
# MAGIC 3. The source parameter is comma separated values, enclosed within brackets as (Veeva_IFCN_LATAM,Veeva)
# MAGIC 4. list_of_excluded_tables - set of tables that should not be considered for deletion of data
# MAGIC 5. schema_name is hardcoded to mart
# MAGIC 6. Error is raised when the tables is neither in list_of_excluded_tables or doesn't have columns that are considered while deletion (Eg : country, source)

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from ast import literal_eval

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

list_of_excluded_tables = {
    "mart_hcpquestionnaireresponse",
    "mart_hcpquestionnaire",
    "mart_mappingrules",
    "mart_channel",
    "mart_country",
    "mart_d2h_timestamps",
    "mart_dates",
    "mart_fact_secondary_sales",
    "mart_medicalcountry",
    "mart_partitions",
    "mart_product",
    "mart_sources",
    "mart_sql_process",
    "mart_sql_process_test",
    "mart_universal_read_log",
    "mart_relatedproduct",
    "mart_productgroup",
    "mart_productgroupproduct",
    "mart_soldto",
    "mart_relatedcustomer",
    "mart_relatedrep",
    "mart_execrelatedproduct",
    "mart_exchangerates",
    "mart_brand",
    "mart_categoryhierarchy",
    "mart_relatedpartitions",
    "mart_calendarmonth",
    "mart_factmonthly",
    "mart_supplyproduct",
    "mart_supplycountry",
    "mart_region",
    "mart_productknowledge",
    "mart_relatedsalesterritory",
}

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text(
    "countries", ""
)  # set of countries that can be passed to sql query eg. ('ES','PT','NG')
dbutils.widgets.text(
    "source", ""
)  # set of countries that can be passed to sql query eg. ('Veeva','Veeva_IFCN_NA','Veeva_IFCN_LATAM')
dbutils.widgets.text("environment", "dev")
dbutils.widgets.text("table_filter", "")

# COMMAND ----------

countries = dbutils.widgets.get("countries")
source = dbutils.widgets.get("source")
environment = dbutils.widgets.get("environment")
tables_to_truncate = dbutils.widgets.get("table_filter")
list_tables_to_truncate = literal_eval(tables_to_truncate)
list_tables_to_truncate = [
    table.strip() for table in list_tables_to_truncate if table.strip()
]
column_dict = {"country": countries, "source": source}

schema_name = f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold"
print(list_tables_to_truncate)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def leval(string):
    try:
        return literal_eval(string)
    except:
        return string


def generate_where_clause(column_dict):
    """Args:
      column_dict : {column_names : column_values}
    Returns:
       WhereClause : Returns WhereClause by parsing countryList and source
    """
    # for each column construct 'columnname in (columnvalues)' clause and add to a list
    where = []
    for values in column_dict:
        if values == "source" and leval(column_dict[values]):
            source_c = str(
                tuple(
                    [
                        i.strip()
                        for i in leval(column_dict[values])
                        .strip("(")
                        .strip(")")
                        .split(",")
                    ]
                )
            ).replace(",)", ")")
            where += ["source in {}".format(source_c)]
        elif leval(column_dict[values]):
            where += ["{} in {}".format(values, column_dict[values])]

    # print('where: {}'.format(where))

    where_clause = ""
    counter = len(where) - 1  # get lenght of list
    for values in where:
        if counter > 0:  # elements that aren't last
            where_clause = where_clause + values + " and "
            counter = counter - 1
        elif counter == 0:  # if last element just append without 'and'
            where_clause = where_clause + values
    return "where " + where_clause


def column_exists(column_name, table_name, database):
    """checks if all columns exists in the given table
    Args:
         columnName (List): A List of columns to check Eg: ['country','source']
         tablename (String): Table to check the columnName in. Eg: 'cycle'
         database (String) : Database of table. Eg: 'mart'
    Returns:
         check_if_columns_exists (Boolean) :  True is all columns exists and False if even 1 column doesn't exist in the table.
    """
    column_namelist = []
    list_columns = spark.catalog.listColumns(f"{database}.{table_name}")

    # create list of columns for specific table
    for columns in list_columns:
        column_namelist.append(columns.name.lower())
    check_if_columns_exists = all(item in column_namelist for item in column_name)

    if check_if_columns_exists == False:
        raise Exception(
            table_name
            + " Table structure doesnt confine to the configuration, check if table has country and source, or it should be added to list_of_excluded_tables"
        )

    return check_if_columns_exists


def process_deletion(schema_name, table_to_consider, column_dict):
    """Args:
    schema_name (String)
    table_to_consider (List)
    column_dict(Dictionary)
    """
    where_clause = generate_where_clause(column_dict)
    for table in table_to_consider:
        print(f"Table name : {schema_name}.{table}")
        print(f"DELETE FROM {schema_name}.{table} {where_clause}")
        spark.sql(f"DELETE FROM {schema_name}.{table} {where_clause}")


def delete_data(schema_name, list_of_excluded_tables, column_dict):
    """delete data from given schema for specified countries and source

    Args:
        schema (List): A List of columns to check Eg: ['country','source']
        countries (String): Countries to delete data for. Eg: ('ES','PT','NG','RU')
        source (String) : Sources to delete data for .Eg : ('Veeva_IFCN_LATAM','Veeva','Cegedim 46 File')
    """

    # schema_list = schema.replace("'",'').replace('(',"").replace(')',"").split(",")
    # for schemas in schema_list: #loop through schemas
    table_to_consider = []
    tablesdf = spark.catalog.listTables(schema_name, pattern="mart_*")

    if list_tables_to_truncate:
        tablesdf = [
            table for table in tablesdf if table.name in list_tables_to_truncate
        ]

    # get list of tables to consider for deletion
    for table in tablesdf:
        table_name = table.name
        table_type = table.tableType
        is_temporary = table.isTemporary
        if (
            table_name.startswith("mart_")
            and not table_name.startswith("mart_deleted_")
            and table_type != "VIEW"
            and table_type != None
            and not is_temporary
            and table_name not in list_of_excluded_tables
        ):
            # check if the columns are available in the tables
            delete_flag = column_exists(
                list(column_dict.keys()), table_name, schema_name
            )
            table_to_consider.append(table_name)

    # starts the deletion process
    process_deletion(schema_name, table_to_consider, column_dict)


# COMMAND ----------

# MAGIC %md
# MAGIC # Delete Data

# COMMAND ----------

delete_data(schema_name, list_of_excluded_tables, column_dict)
