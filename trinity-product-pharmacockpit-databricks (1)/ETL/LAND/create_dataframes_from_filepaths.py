"""This module contains functions that will create dataframes from file paths.
"""

import IPython
from pyspark.sql.functions import col

from ETL.GLOBALS.etl_config import spark

# unhash if required to create spark instance in this module
# spark = IPython.get_ipython().user_ns["spark"]


def create_dataframes_from_filepaths(
    files_to_land, file_type, schema=None, spark_read_options=None
):
    """Creates a list of dataframes, each dataframe corresponding to a file path in the
    files_to_land list. If a file path in files_to_land list does not exist, skip that
    file path.

    Args:
        files_to_land (list of strings): list of file paths.
        file_type (string): type of file being landed.
            Must be valid argument for spark read format option.
            Eg. 'csv' or 'parquet'
        schema (structed type): structured schema.
            Must be valid argument for spark read schema option
        spark_read_options (dict): additional options to pass to spark read function.
            Eg {'inferschema':'true'}

    Returns:
        A list of spark dataframes.
    """

    # if options False create empty dict to pass as options
    if not spark_read_options:
        spark_read_options = {}

    # empty list to collect dataframes
    dataframe_list = []

    # add file not exsists exceptions

    for fp in files_to_land:
        fp = fp.replace("dbfs:", "")
        print(f"Creating df from {fp}", end="\t")
        try:
            if schema:
                df = (
                    spark.read.format(file_type)  # pylint: disable=undefined-variable
                    .options(**spark_read_options)
                    .schema(schema)
                    .load(fp)
                    .withColumn("Source_Filename", col("_metadata.file_path"))
                )

            else:
                df = (
                    spark.read.format(file_type)  # pylint: disable=undefined-variable
                    .options(**spark_read_options)
                    .load(fp)
                    .withColumn("Source_Filename", col("_metadata.file_path"))
                )

            print("Done.")
            dataframe_list.append(df)

        except Exception as e:
            print("Failed.")
            print(e)

    return dataframe_list
