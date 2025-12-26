"""This module contains a function that will create temp tables using spark."""

from ETL.LAND.build_schema import build_schema
from ETL.LAND.create_dataframes_from_filepaths import create_dataframes_from_filepaths
from ETL.LAND.format_filepath import format_filters, format_multiple_file_paths
from ETL.LAND.manipulate_dataframe import rename_columns
from ETL.LAND.union_dataframes import union_dataframes


def spark_read_file(
    file_structure,
    file_type,
    view_name,
    schema=None,
    spark_read_options=None,
    p_dict=None,
    columns_to_rename=None,
):
    """Using a template file structure and a dictionary to populate it, land the data corresponding to
    the file paths as a single temporary view.

    Args:
        file_strutcure (string): a template file path.
            The template corresponds to a single archived data set with optional
            placeholders representing partitions of the data.
        file_stype (string): file type.
            Options: 'csv' or 'parquet'.
        view_name (string): name of created temp view.
        schema (list): list representing schema.
            Used to create structured schema with build_schema function.
        spark_read_options (dictionary): options to pass to spark.read function call.
        p_dict (dictionary): dict or list of dicts.
            Dictionary representing the partitions of data to land.
        columns_to_rename: list of dicts.
            Dictionary contains config data regarding columns to rename.

    Returns:
        True if temp view created, otherwise False.

    Example usage:

    The following function call will create a temproary view named 'Land_Call'
    consisting of data in the files of the folder /archive/Raw/veeva/Call/tenant_id=NA133.

    args = {
    'file_structure' : '/archive/Raw/veeva/Call/tenant_id={partition_1}/month_id={partition_2}',
    'file_type' : 'parquet',
    'view_name' : 'Land_Call',
    'schema' : False,
    'spark_read_options' : {"inferschema":"true"},
    'p_dict' : {'partition_1':'NA133'},
    'columns_to_rename' : [{'tenant_id': 'Newspage_HC_MX', 'source_column': 'Txt1', 'rename_column': 'IsMSL'}]
    }

    spark_read_file(**args)
    """

    files_to_land = format_multiple_file_paths(file_structure, p_dict)

    if schema:
        schema = build_schema(schema)

    df_list = create_dataframes_from_filepaths(
        files_to_land, file_type, schema, spark_read_options
    )

    # returns False if df_list empty
    df = union_dataframes(df_list)
    # Columns renaming feature call; Adds new columns to a dataframe basing on a config data (for a specific p_dict['p1'] = tenant_id).
    if columns_to_rename:
        df = rename_columns(df, columns_to_rename, p_dict["p1"])

    if df:
        df.createOrReplaceTempView(view_name)
        print(f"Temporary table `{view_name}` created.")
        print(f"Row count: {df.count()}")
        return True
    else:
        print("Failed to land any data.")
        return False


def spark_read_delta(file_structure, view_name, filters=None, p_dict=None):
    """doc string for  function"""

    # create_dataframes_from_filepaths function requires list of file paths
    files_to_land = [file_structure]

    df_list = create_dataframes_from_filepaths(files_to_land, file_type="delta")

    # create_dataframes_from_filepaths returns list of dataframes
    # delta will always be one dataframe, or empty list if landing failed
    if df_list == []:
        print("Failed to land any data.")
        return False
    else:
        df = df_list[0]

    # if filters exist populate them with p_dict
    if filters:
        filter_df = format_filters(filters, p_dict)
    else:
        filter_df = False

    # if filter statement returned apply it to dataframe
    if filter_df:
        print(f"Applying filter: '{filter_df}'")
        df = df.filter(filter_df)

    df.createOrReplaceTempView(view_name)
    print(f"Temporary table `{view_name}` created.")
    print(f"Row count: {df.count()}")
    return True
