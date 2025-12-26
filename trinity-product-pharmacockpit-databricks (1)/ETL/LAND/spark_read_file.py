"""This module contains a function that will create temp tables using spark."""

from ETL.LAND.build_schema import build_schema
from ETL.LAND.create_dataframes_from_filepaths import create_dataframes_from_filepaths
from ETL.LAND.format_filepath import format_multiple_file_paths
from ETL.LAND.union_dataframes import union_dataframes


def spark_read_file(
    file_structure,
    file_type,
    view_name,
    schema=None,
    spark_read_options=None,
    p_dict=None,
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
    'p_dict' : {'partition_1':'NA133'}
    }

    spark_read_file(**args)
    """

    files_to_land = format_multiple_file_paths(file_structure, p_dict)

    if schema:
        schema = build_schema(schema)

    files_to_land = files_to_land.replace("dbfs:", "")
    df_list = create_dataframes_from_filepaths(
        files_to_land, file_type, schema, spark_read_options
    )

    # returns False if df_list empty
    df = union_dataframes(df_list)

    if df:
        df.createOrReplaceTempView(view_name)
        print("Temporary table `{}` created.".format(view_name))
        return True
    else:
        print("Failed to land any data.")
        return False
