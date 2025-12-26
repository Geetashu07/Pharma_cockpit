# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC ###notebook to build views in consumption environment
# MAGIC - process_salesextableslist(schema='All') : checks if there are any new tables in the specified schema or default(gold,medicalsalesmart)
# MAGIC - recreateviews(schema = False, tables = False) : create or replace views based on parameters passed. eg : recreateviews(['gold'],) , recreateviews(['medicalsalesmart'],) , recreateviews(['gold'],['call'])

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.utils import set_owner

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "")  # sql_process_key

# COMMAND ----------

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

# considerlist
# check for case .lower()
# get rid of project specific words


def process_salesextablelist(schema="All"):
    """Checks and adds if there are any new tables added in gold
    set default configuration if its a new tables"""

    if schema == "All":
        # goldtables = spark.sql('show tables in gold').collect()
        schema = "sales_pharma_cockpit_gold"
        tablesList = spark.sql(
            f"show tables in trinity_{environment}_domain_sales.{schema}"
        ).collect()
        goldtables = [row for row in tablesList if row.tableName.startswith("gold")]
        tables = goldtables
    else:
        tables = spark.sql(
            f"""show tables in trinity_{environment}_domain_sales.{schema}"""
        ).collect()
    # print(tables)
    tables_in_salesextablelist = [
        i.table_name
        for i in spark.sql(
            f"Select table_name from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist"
        ).collect()
    ]
    for table in tables:
        if table["tableName"] in tables_in_salesextablelist:
            continue
        else:
            query = f"""INSERT INTO  trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist VALUES ('{table['tableName']}','FALSE','{schema}')"""
            print(query)
            spark.sql(query)
            print(
                f"There is new table {table['tableName']} found in {schema} and is added to trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist, Please add configuration if required"
            )


# COMMAND ----------


def get_columns(SourceTable, SourceSchema):
    """get columns names for respective sourceschema.sourcetable
    Args : SourceTable String : Name of the table in source
           SourceShema String : Name of Schema in Source(gold/medicalsalesmart)"""
    column_list = spark.catalog.listColumns(
        f"trinity_{environment}_domain_sales.{SourceSchema}.{SourceTable}"
    )
    # print(query)
    privacy_exclude_columns = spark.sql(
        f"select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesexconfigs where configuration_key = 'privacy_exclude_columns'"
    ).collect()
    for row in privacy_exclude_columns:
        Excludecolumn_list = row["is_member"]

    column = ""
    for columns in column_list:
        if columns[0] not in Excludecolumn_list:
            # print(columns[0])
            column = column + "," + columns[0]
    return column[:0] + "" + column[0 + 1 :]


# COMMAND ----------


def validatearguments(schema, tables):
    if schema == False:
        schema = tuple(
            [
                i.source_schema
                for i in spark.sql(
                    f"select distinct(source_schema) from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesexconfigs"
                ).collect()
            ]
        )

    if schema != False:
        if len(tuple(schema)) == 1:
            schema = str(tuple(schema)).replace(",", "")
        else:
            schema = tuple(schema)

    if tables == False:
        tables = tuple(
            [
                i.table_name
                for i in spark.sql(
                    f"select table_name from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist"
                ).collect()
            ]
        )

    if tables != False:
        if len(tuple(tables)) == 1:
            tables = str(tuple(tables)).replace(",", "")
        else:
            tables = tuple(tables)

    return (schema, tables)


# COMMAND ----------


def createviews(salesextablelist, configurations, schema):
    """Creates views using configurations
    Args: table row : passed from recreateviews
          configurations List : passed from recreateviews"""
    for value in salesextablelist:
        table = value["table_name"]
        configuration_key = value["configuration_key"]
        for config in configurations:
            if config["configuration_key"] == configuration_key:
                # extract values from list
                source_schema = config["source_schema"]
                destination_schema = config["destination_schema"]
                is_member = config["is_member"]
                table_name = value["table_name"]
                columns = get_columns(value["table_name"], source_schema)

                create = f"CREATE OR REPLACE VIEW trinity_{environment}_domain_sales.{destination_schema}.VW_{table_name} AS \n"
                select = f"""SELECT {columns} FROM trinity_{environment}_domain_sales.{source_schema}.{table_name}"""
                # variables used for formatting is_member clause
                is_member_string = "is_member"
                final_string = ""
                values = 0
                # format is_member function based on configuration
                if len(is_member) == 0:
                    is_member = ""
                if is_member != "":
                    for values in range(len(is_member)):
                        if values == len(is_member) - 1:
                            final_string = (
                                final_string
                                + is_member_string
                                + "("
                                + is_member[values]
                                + ")"
                            )
                        else:
                            final_string = (
                                final_string
                                + is_member_string
                                + "("
                                + is_member[values]
                                + ")"
                                + " and "
                            )

                    where = " where (" + final_string + ") OR is_member('admins')"
                else:
                    where = ""

                query = create + select + where
                print(query)
                spark.sql(query)
                set_owner(
                    f"trinity_{environment}_domain_sales.{destination_schema}.VW_{table_name}"
                )
                print("--------------------------------------")


# COMMAND ----------


def recreateviews(schema=False, tables=False):
    """CREATE/REPLACE salesex views
    Uses etl.salesextablelist and etl.salesexconfigs to  create views
    Args: schema (String) : by default takes All(gold,medicalsalesmart)
          tables (List) : by default takes All tables
    """
    # validate parameters
    schema, tablesarray = validatearguments(schema, tables)

    tablesexistsin = [
        i.table_name
        for i in spark.sql(
            f"select table_name from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist"
        ).collect()
    ]
    if tables != False:
        for row in tables:
            if row not in tablesexistsin:
                print(
                    "Table "
                    + row
                    + " Does not exist in etl_salesextablelist please run process_salesextablelist() or check tablename"
                )
        salesextablelist = spark.sql(
            f"""select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist where table_name in {tablesarray} and configuration_key!='FALSE' """
        ).collect()
    # check for parameters passed and retrive tablenames and their configuration_key
    elif tables == False:
        salesextablelist = spark.sql(
            f"select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesextablelist where configuration_key!='FALSE'"
        ).collect()

    # retrieve configurations for specific table and configuration_key combination
    configurations = spark.sql(
        f"""select * from trinity_{environment}_domain_sales.sales_pharma_cockpit_config.etl_salesexconfigs where source_schema in {schema}  """
    ).collect()
    createviews(salesextablelist, configurations, schema)


# COMMAND ----------

# MAGIC %md
# MAGIC # Create Views

# COMMAND ----------

recreateviews(False, False)
