"""This module contains functions that will create structured schemas that 
can be passed to the schema argument of a spark read function.

Each schema function will parse a list of some type into a structured schema."""

from pyspark.sql.types import *  # pylint: disable=W0614


def build_schema_of_strings(columns, nullable=True):
    """Create a spark schema of strings for the column names provided.

    The schema created by this function can be passed as the schema argument to the spark
    read function.

    Args:
      column_names (list of strings): list of column names.
      nullable (bool): allow nulls in table.

    Returns:
      Structured schema of strings.
    """

    string_schema = StructType(
        [StructField(column, StringType(), nullable) for column in columns]
    )

    return string_schema


def build_custom_schema(schema, nullable=True):
    """Create a schema using a list of column name, type pairs.

    The types correspond to data types shown with a sql show columns from table command,
    these values are mapped to the corresponding spark dataframe type and compiled into a
    schema.
    The schema created by this function can be passed as the schema argument to the spark
    read function.

    Args:
      schema (list of lists of strings): a list of [column,type] pairs

    Retruns:
      Structured schema.
    """
    # append Type() where type is string with no brakets
    # add Type before brakets where they exist
    schema = [
        [col[0], col[1][: col[1].find("(")] + "Type" + col[1][col[1].find("(") :]]
        if "(" in col[1]
        else [col[0], col[1] + "Type()"]
        for col in schema
    ]

    # do an evaluation of types to convert them to proper spark type
    processed_schema = StructType(
        [StructField(column[0], eval(column[1]), nullable) for column in schema]
    )

    return processed_schema


def build_schema(schema):
    """Infer which schema function to run and execute it.

    Args:
      schema: list of strings, list of lists or structured schema.

    Returns:
      Structured schema.
    """

    # list of strings, use build_schema_of_strings
    if type(schema[0]) == str:
        processed_schema = build_schema_of_strings(schema)

    # list of custom column, type pairs, use build_custom_schema
    elif type(schema[0]) == list:
        processed_schema = build_custom_schema(schema)

    # if struct type already in correct format, return dict
    elif type(schema) == StructType:
        processed_schema = schema

    return processed_schema
