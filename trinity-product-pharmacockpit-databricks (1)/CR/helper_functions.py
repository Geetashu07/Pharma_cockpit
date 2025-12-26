"""This module provides functions that will help with change requests.
"""


import IPython

spark = IPython.get_ipython().user_ns["spark"]


def restore_delta_version(schema, table, version):
    """Restore a previious version of a delta table in place.
    Should be used when schema is same between current and version.

    Args:
        table (string): schema.table eg mart.call
        version (int): version to restore to."""

    spark.sql(f"SELECT * FROM {schema}.{table} VERSION AS OF {version}")

    spark.sql(f"DELETE FROM {schema}.{table}")
    spark.sql(
        f"INSERT INTO {schema}.{table} SELECT * FROM {schema}.{table} VERSION AS OF {version}"
    )


def add_column_to_delta(table, column, column_type, after):
    """Add a column to delta table.

    Args:
        table (String): schema.table eg mart.call
        column (string): column name to add.
        column_type (string): data type of new column.
        after (String): new column placed after this column"""

    query = f"ALTER TABLE {table} ADD COLUMN {column} {column_type} AFTER {after}"
    print(query)

    spark.sql(query)


def drop_column_from_delta(schema, table, column_list):
    """Drops list of columns from table and overwrites table in place.
    Preserves partitions.

    Args:
      table (string): table name eg mart.call
      column_list (list): list of strings, columns to drop."""

    column_set = tuple(column_list)

    detail = spark.sql(f"DESCRIBE DETAIL {schema}.{table}").collect()[0]

    table_type = detail[0]
    assert table_type == "delta"
    partition_list = detail[7]
    partition_set = tuple(partition_list)

    (
        spark.sql(f"SELECT * FROM {schema}.{table}")
        .drop(*column_set)
        .write.partitionBy(*partition_set)
        .format("delta")
        .mode("OVERWRITE")
        .option("overwriteSchema", "true")
        .saveAsTable(f"{schema}.{table}")
    )

    print(f"Dropped {column_set} from {schema}.{table}")

    return True


def create_gold_view(schema, table):
    """For schema, table will create gold view.

    If table has DQ columns they will be dropped and a 'DQ=1' clause will be added to where statement.
    Where table has isdeleted column a 'isDeleted=False' clause will be added to where statement.

    Args:
        schema (string): schema of source table eg mart.
        table (string): table name eg. call."""

    columns = [
        i.col_name
        for i in spark.sql("show columns from {}.{}".format(schema, table)).collect()
    ]

    add_to_query = []

    if "DQ" in columns:
        columns.remove("DQ")
        columns.remove("DQR")
        add_to_query += ["DQ = 1"]

    if "isdeleted" in [i.lower() for i in columns]:
        add_to_query += ["IsDeleted = False"]

    columns_for_query = ", ".join(columns)

    if add_to_query == []:
        where = ""
    else:
        where = " WHERE " + " AND ".join(add_to_query)

    create = "CREATE OR REPLACE VIEW gold_views.{} AS \n".format(table)

    select = f"""SELECT t1.*,p.PartitionCode FROM  
                ( SELECT {columns_for_query} FROM {schema}.{table} {where}) AS t1 
                JOIN {schema}.mart_partitions AS p 
                ON p.PartitionColumn1 = t1.Country AND p.PartitionColumn2 = t1.Source
                """
    query = create + select
    print(query)
    spark.sql(query)


def identify_duplicates(schema, table, columns, view_name=False):
    """Create a temp view showing duplicate values.

    Args:
        table (string): table or view name eg mart.call or merge_final
        columns (string or list of strings): columns to search for duplicates.
        view_name (string): optional, name of duplicate view.
            If not provided default name of table+'_duplicates' is used.
    """
    if type(columns) == str:
        columns = [columns]
    partition = ",".join(columns)

    if not view_name:
        view_name = table + "_duplicates"

    query = f"""CREATE OR REPLACE TEMP VIEW {view_name} AS
                SELECT * FROM 
                (SELECT *, COUNT({partition}) OVER (PARTITION BY {partition}) AS _count FROM {table})
                WHERE _count>1 """
    print(query)
    spark.sql(query)


def show_create_table(schema, table, get=False):
    """Prints a create table statement to console.

    Prints a create table statement.
    Can also return create table statement as string

    Args:
        table_name (string): table to return create table statement for.
        get (bool): if True, return the create table statement as a string"""

    statement = spark.sql(f"SHOW CREATE TABLE {schema}.{table}").collect()[0][
        "createtab_stmt"
    ]
    print(statement)

    if get:
        return statement


def deep_ls(path: str, max_depth=1, reverse=False, key=None, keep_hidden=False):
    """List all files in base path recursively.
    List all files and folders in specified path and subfolders within maximum recursion depth.
    Parameters
    ----------
    path : str
        The path of the folder from which files are listed
    max_depth : int
        The maximum recursion depth
    reverse : bool
        As used in `sorted([1, 2], reverse=True)`
    key : Callable
        As used in `sorted(['aa', 'aaa'], key=len)`
    keep_hidden : bool
        Keep files and folders starting with '_' or '.'
    """

    # Hidden files may be filtered out
    condition = None if keep_hidden else lambda x: x.name[0] not in ("_", ".")

    # List all files in path and apply sorting rules
    li = sorted(filter(condition, dbutils.fs.ls(path)), reverse=reverse, key=key)

    # Return all files (not ending with '/')
    for x in li:
        if x.path[-1] is not "/":
            yield x

    # If the max_depth has not been reached, start
    # listing files and folders in subdirectories
    if max_depth > 1:
        for x in li:
            if x.path[-1] is not "/":
                continue
            for y in deep_ls(x.path, max_depth - 1, reverse, key, keep_hidden):
                yield y

    # If max_depth has been reached,
    # return the folders
    else:
        for x in li:
            if x.path[-1] is "/":
                yield x
