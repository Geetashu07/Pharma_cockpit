"""The spark_read_metadata function is used to land a table of metadata corresponding to 
the schemas provided in the partition dictionary (p_dict). 

The scripts have been configured agaito work with databricks runtime version 7.3, spark 3.0.1
"""

import pandas as pd

from ETL.GLOBALS.etl_config import spark


def spark_read_metadata(view_name, p_dict=None, get="columns"):
    """Land the metadata for schemas listed in the partition dictionary.

    Args:
        view_name (string): name of the landed table.
        p_dict (dict): dictionary with key p1 and value a list of databases.
        get (sting): 'columns' or 'tables', metadata to retrieve.

    """

    if not p_dict or not p_dict.get("p1"):
        raise Exception(
            "No or incorrect partition dictionary provided. p_dict argument should be a dictionary with key 'p1' and value a list of databases. For example {'p1':['mart','gold']}."
        )
    else:
        database_list = p_dict["p1"]

    tables = []
    # for each database determine table informating using spark catalog
    for database in database_list:
        table_list = spark.catalog.listTables(database)
        tables += [
            {
                "tableName": i[0],
                "database": i[1],
                "description": str(i[2]).replace("['", "").replace("']", ""),
                "tableType": i[3],
                "isTemporary": i[4],
            }
            for i in table_list
        ]

    tables = [i for i in tables if i["isTemporary"] == "MANAGED"]
    # tables = [i for i in tables if not i['isTemporary']]

    if get == "columns":
        metadata_df = get_column_df(tables)
    elif get == "tables":
        metadata_df = get_table_df(tables)
    elif get == "create":
        metadata_df = get_create_df(tables)

    df = spark.createDataFrame(metadata_df)
    df.createOrReplaceTempView(view_name)

    print(f"Temporary table `{view_name}` created.")
    print(f"Row count: {df.count()}")

    return True


def get_column_df(tables):
    """Return pandas databframe of column metadata given list of tables."""

    all_column_metadata = []

    for table in tables:
        column_list = spark.catalog.listColumns(
            table["database"] + "." + table["description"] + "." + table["tableName"]
        )
        ordinal_position = 1
        for col in column_list:
            # column_metadata = [table['database'], table['tableName']]+[col[index] for index in range(len(col))]+[ordinal_position]
            column_metadata = [
                table["database"] + "." + table["description"],
                table["tableName"],
                col.name,
                col.description,
                col.dataType,
                col.nullable,
                col.isPartition,
                col.isBucket,
                ordinal_position,
            ]
            all_column_metadata.append(column_metadata)
            ordinal_position += 1

    column_metadata_columns = [
        "database",
        "table",
        "columnName",
        "description",
        "dataType",
        "nullable",
        "isPartition",
        "isBucket",
        "ordinalPosition",
    ]
    df_columns = pd.DataFrame(all_column_metadata, columns=column_metadata_columns)
    df_columns.fillna("None", inplace=True)
    return df_columns


def get_table_df(tables):
    """Return pandas databframe of table metadata given list of tables."""

    all_table_metadata = []

    for table in tables:
        if table["tableType"] != "VIEW":  # cannot use describe detail on view
            # collect result of describe detail sql command, collect as list and add to metadata list
            table_data = spark.sql(
                f"DESCRIBE DETAIL {table['database']}.{table['description']}.{table['tableName']}"
            ).collect()[0]
            table_metadata = [
                table["database"] + "." + table["description"],
                table["tableName"],
            ] + [table_data[index] for index in range(len(table_data))]
            all_table_metadata.append(table_metadata)
        else:
            # make up data for views, with data types that match what
            # the data types returned from the describe detail command
            table_metadata = [
                table["database"] + "." + table["description"],
                table["tableName"],
                "view",
                None,
                f"{table['database']}.{table['description']}.{table['tableName']}",
                table["description"],
                None,
                None,
                None,
                [],
                0,
                0,
                None,
                None,
                None,
            ]
            all_table_metadata.append(table_metadata)

    table_metadata_columns = [
        "database",
        "table",
        "format",
        "id",
        "name",
        "description",
        "location",
        "createdAt",
        "lastModified",
        "partitionColumns",
        "clusteringColumns",
        "numFiles",
        "sizeInBytes",
        "properties",
        "minReaderVersion",
        "minWriterVersion",
        "tableFeatures",
        "statistics",
    ]
    df_tables = pd.DataFrame(all_table_metadata, columns=table_metadata_columns)
    df_tables["partitionColumns"] = [
        "None" if x == [] else ",".join(x) for x in df_tables["partitionColumns"]
    ]
    df_tables.fillna(value={"numFiles": 0, "sizeInBytes": 0}, inplace=True)
    df_tables.fillna("None", inplace=True)
    df_tables.drop(
        labels=[
            "id",
            "createdAt",
            "lastModified",
            "minReaderVersion",
            "minWriterVersion",
            "properties",
        ],
        axis=1,
        inplace=True,
    )
    return df_tables


def get_create_df(tables):
    """Return pandas databframe of create table statements given list of tables."""
    all_create_metadata = []

    for table in tables:
        create = spark.sql(
            f"SHOW CREATE TABLE {table['database'] + '.' + table['description']}.{table['tableName']}"
        ).collect()[0][0]
        table_metadata = [
            table["database"] + "." + table["description"],
            table["tableName"],
        ] + [create]
        all_create_metadata.append(table_metadata)

    create_metadata_columns = ["database", "table", "createStatement"]
    df_create = pd.DataFrame(all_create_metadata, columns=create_metadata_columns)
    return df_create
