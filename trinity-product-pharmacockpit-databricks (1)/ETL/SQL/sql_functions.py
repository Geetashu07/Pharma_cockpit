"""This module contains functions that are used to collect sql scripts, prepare them for
execution and execute them.

SQL scripts can be collected from filepaths or version controlled repositories.

Sql scripts are prepared by replacing placeholders in the scripts with values
required to perform execution on a specific data set. In this way sql scripts
can be shared by multiple etl processes when there are only minor paramaterisable
differences between them (eg a list of countries or a source system)."""

from datetime import datetime

from pyspark.sql.functions import array, col, explode, lit, struct

from ETL.GLOBALS.etl_config import spark
from ETL.SQL.get_script import get_script
from ETL.SQL.prepare_script import prepare_script


def simple_sql(
    sql_file_path,
    root=False,
    api=False,
    format_style=False,
    sql_dictionary=False,
    execute=True,
):
    """For a given sql file path, collect the raw sql script, format is using the
    sql_dictionary and execute.
    execute.

    Args:
        sql_file_path (string): path to sql file.
        root (string): root folder to pre append to sql_file_path
        api (instantiated AzureAPI object):
            Api object used to retrieve text file.
        format_style (string): format function to call.
            Options: 'replace', 'format' or False.
        sql_dictionary (dictionary): key value pairs for formatting.
        execute: bool: if True execute sql scripts.
                If False, return sql scripts.

    Returns:
        str: Concatenated SQL queries separated by semicolons.
    """

    # Get script from repo if api provided, else read from file_path
    raw_script = get_script(sql_file_path, root, api)

    # Prepare sql script by populating placeholders
    script = prepare_script(raw_script, sql_dictionary, format_style)

    # Execute sql scripts.
    # Replace address issue where some contributors new line notation is different
    script = script.replace(";\r\n", ";\n")

    if not execute:
        print(script)
        return script

    scripts = script.split(";\n")
    for s in scripts:
        if len(s.strip()) == 0:
            continue
        print(datetime.now().strftime("%y-%m-%d %H:%M:%S"))
        print(s)
        spark.sql(s)
        print()

    return script


def scd_sql(
    sql_file_path,
    scd_list,
    root=False,
    api=False,
    format_style=False,
    sql_dictionary=False,
    execute=True,
):
    """For a given sql file path, collect the raw sql script, embellish the
    sql_dictionary using table metadata, format the script with the sql_dictionary
    and execute.

    sql_dictionary embelishments create variables reuired to perform slowly changing
    dimensions (SCD) etl process.

    The following sql_dictionary keys are mandatory arguments that
    facilitate the creation of extra sql_dictionary key value pairs:
        - environment (eg mart)
        - target_table (eg sales_territory_history)
        - id_column (of target table)

    Args:
        sql_file_path (string): path to sql file.
        scd_list (list): change capture columns.
            The columns for which scd is capturing the change of.
        root (string): root folder to pre append to sql_file_path
        api (instantiated AzureAPI object):
            Api object used to retrieve text file.
        format_style (string): format function to call.
            Options: 'replace', 'format' or False.
        sql_dictionary (dictionary): key value pairs for formatting.
        execute: bool: if True execute sql scripts.
                If False, return sql scripts.

    Returns:
        str: Concatenated SQL queries separated by semicolons.
    """

    # Get script from repo if api provided, else read from file_path
    raw_script = get_script(sql_file_path, root, api)

    # use python to generate additional elements for sql_dictionary
    scd_string = ", ".join(scd_list)
    sql_dictionary["scd_string"] = scd_string

    columns = list(
        spark.table(
            f"{sql_dictionary['environment']}.{sql_dictionary['target_table']}"
        ).columns
    )
    sql_dictionary["columns"] = ", ".join(columns)
    sql_dictionary["srcColumns"] = ", ".join([f"src.{c}" for c in columns])

    srcTgtJoinTarget = (
        f"tgt.{sql_dictionary['id_column']} = src.{sql_dictionary['id_column']}"
    )
    sql_dictionary["srcTgtJoinTarget"] = srcTgtJoinTarget

    scd_included = scd_list + [
        "CreatedById",
        "LastModifiedById",
        "CreatedDate",
        "LastModifiedDate",
        "ETLDate",
        "SourceFile",
        "StartDate",
        "EndDate",
        "IsLatest",
        "DQ",
        "DQR",
        "IsActive",
    ]

    sql_dictionary["nonSCDColumns"] = ", ".join(
        ["tgt.{0}=src.{0}".format(c) for c in columns if c not in scd_included]
    )

    # Prepare sql script by populating placeholders
    script = prepare_script(raw_script, sql_dictionary, format_style)

    # Execute sql scripts.
    # Replace address issue where some contributors new line notation is different
    script = script.replace(";\r\n", ";\n")

    if not execute:
        print(script)
        return script

    scripts = script.split(";\n")
    for s in scripts:
        if len(s.strip()) == 0:
            continue
        print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        print(s)
        spark.sql(s)
    return script


def transform_to_key_val_sql(
    transform_by_list,
    root=False,
    api=False,
    format_style=False,
    sql_dictionary=False,
    execute=True,
):
    """
    Description:
    This function is used to create a temp view of key(columnname),value(row value)
    Eg: Input Table : Serial,FirstName,LastName
                        0,  A  , B
          Output Table : Serial     Key     Value
                            0     FirstName   A
                            0     LastName    B

    Args:
        transform_by_list (List) : columns to keep as is. Eg: ["Serial"] or ["Serial","ON"]
        api (instantiated AzureAPI object): Api object used to retrieve text file.
        sql_dictionary (dictionary): key value pairs for formatting.
        execute: Just a placeholder, so that the function can be used in a pipeline without failing.
    """

    print("Transforming the file to Key-Value pair...")
    input_table_name = sql_dictionary["input_table_name"]
    output_table_name = sql_dictionary["output_table_name"]

    input_df = spark.sql(f"""Select * from {input_table_name}""")
    new_column_names = [
        c.replace(".", "_") for c in input_df.columns
    ]  # replace "." to "_"
    input_df_stage = input_df.toDF(
        *new_column_names
    )  # Create a temp df with new columnnames

    # gets datatypes and column names to be converted to Key,Val pairs
    columns, datatypes = zip(
        *((c, t) for (c, t) in input_df_stage.dtypes if c not in transform_by_list)
    )

    # Create and explode an array of (column_name, column_value) structs
    keyvaluepair = explode(
        array([struct(lit(c).alias("key"), col(c).alias("val")) for c in columns])
    ).alias("keyvaluepair")

    input_df_stage.select(transform_by_list + [keyvaluepair]).select(
        transform_by_list + ["keyvaluepair.key", "keyvaluepair.val"]
    ).createOrReplaceTempView(output_table_name)
    print("Output table available as " + output_table_name)
