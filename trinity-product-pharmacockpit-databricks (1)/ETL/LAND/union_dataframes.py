"""This module contains a function that can union multiple dataframes into a single
dataframe (featuring only columns that exist in all dataframes)."""

from functools import reduce

from pyspark.sql import DataFrame


def union_dataframes(dataframe_list):
    """For a list of dataframes, union the dataframes, selecting only
    columns that are shared by all dataframes.

    Args:
    dataframe_list (list): A list of 0 or more spark dataframes

    Returns:
        Spark dataframe (or False when dataframe_list is empty)."""

    # if dataframe_list is empty return False
    if dataframe_list == []:
        return False

    if len(dataframe_list) == 1:
        return dataframe_list[0]

    # iterate through dataframes to determine columns shared with all dataframes
    reduce_list = [(dataframe_list[0].columns)] + list(dataframe_list[1:])
    columns = list(reduce(lambda x, y: set(x) & set(y.columns), reduce_list))

    # filter dataframes for given columns
    dataframe_list = [i.select(columns) for i in dataframe_list]

    # union dataframes
    dataframe = reduce(DataFrame.unionAll, dataframe_list)

    return dataframe
