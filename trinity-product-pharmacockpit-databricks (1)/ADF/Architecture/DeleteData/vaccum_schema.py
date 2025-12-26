# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import re
import time

import numpy as np
from pyspark.sql.functions import col

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("database_list", "[]")
dbutils.widgets.text("retention_period_in_hours", "720")
dbutils.widgets.text("is_dry_run", "False")

# COMMAND ----------

# remove [,],(,),'," and any space from database_list and split it to create list of databases
database_list = re.sub(
    """\[|\]|\'|\"|\(|\)|\s""", "", str(dbutils.widgets.get("database_list"))
).split(",")
retention_period_in_hour = int(dbutils.widgets.get("retention_period_in_hours"))
is_dry_run = eval(dbutils.widgets.get("is_dry_run"))

print(database_list, retention_period_in_hour, is_dry_run)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def get_dir_size(path):
    """Function to get the total size of all the contents in a dir. The output will be in Bytes (divide by 1024 x 1024 to get MB)."""
    dir_size = 0
    directory_content_list = dbutils.fs.ls(path)
    for file_info in directory_content_list:
        if file_info.isDir():
            dir_size += get_dir_size(
                file_info.path
            )  # If the content inside the dir is a dir itself, recursively call the function again to get size of sub dir
        dir_size += file_info.size

    return dir_size


def create_empty_df(column_name_list):
    """Function to dinamically create an empty dataframe with columns = items of input list. All the columns will be of string type"""
    column_query = ""
    for column in column_name_list:
        column_query += f"'empty_val' as {column},"

    empty_df = spark.sql(f"SELECT {column_query[:-1]}")
    empty_df = empty_df.filter(
        empty_df[f"{column_name_list[0]}"] != "empty_val"
    )  # remove all rows from dataframe
    return empty_df


def append_spark_dataframe(append_to_df, append_from_df):
    """This function appends the rows of 'append_from_df' to 'append_to_df'. The column names and order of columns of both the dataframes must be same"""
    if append_to_df.columns == append_from_df.columns:
        append_to_df = append_to_df.union(append_from_df)
        return append_to_df
    else:
        assert (
            False
        ), "Columns and order of columns of both the dataframe should be same"


# COMMAND ----------

# MAGIC %md
# MAGIC # Vaccum
# MAGIC
# MAGIC ```
# MAGIC Vacuum plan:
# MAGIC * Find the path of files to be vacuumed
# MAGIC * generate a dataframe that will show summary of schema and tables that will be deleted
# MAGIC * if dry_run = False, perform vacuum
# MAGIC ```

# COMMAND ----------

vacuum_summary_df = create_empty_df(
    [
        "database",
        "table_name",
        "vacuummed_data_size_in_mb",
        "vacuum_period_in_hours",
        "is_dry_run",
        "vacuum_time_in_sec",
        "vacuum_timestamp",
        "error_remark",
    ]
)

for database in database_list:
    database = database.replace("'", "").replace('"', "")

    # Set the current catalog
    catalog_name = database.split(".")[0]
    database_name = database.split(".")[1]
    spark.sql(f"USE CATALOG {catalog_name}")

    table_info_df = spark.sql(f"SHOW TABLES FROM {database}")

    for table_name_row_object in table_info_df.select("tableName").collect():
        table_name = table_name_row_object.tableName
        if (
            table_name == "d2h_timestamps"
        ):  # Ignore this table as it contains alot of small files and vacuum is very less.
            continue
        # If table is a view, check for next table to vacuum
        table_type_df = spark.sql(
            f"SHOW TABLE EXTENDED IN {database} LIKE '{table_name}'"
        )
        table_type = table_type_df.filter(
            table_type_df["information"].contains("Type: VIEW")
        ).count()

        if table_type > 0:
            print(f"{database}.{table_name} is a view. Cannot vacuum")

        else:
            # First perform dry run to get the file names that will be deleted, Then find the size of these files to create a summary for deleted files
            #      query = f"VACUUM `{database}`.`{table_name}` RETAIN {retention_period_in_hour} HOURS DRY RUN"
            # print(query)           # To see the database and table that will be vacuumed

            #       try:
            #         vacuum_start_time = time.time()
            #         path_of_files_to_delete_df = spark.sql(query)       # Dataframe of file names that will be deleted for a table
            #         vacuum_end_time = time.time()
            #       except Exception as e:
            #         # If dry run cannot be performed, record the error message for the table in vacuum summary
            #         print(f"{database}.{table_name} cannot be dry runned. Error: {e}")
            #         union_query = f"""SELECT '{database}' as schema
            #                                  , '{table_name}' as table_name
            #                                  , null as vacuummed_data_size_in_mb
            #                                  , {retention_period_in_hour} as vacuum_period_in_hours
            #                                  , '{is_dry_run}' as is_dry_run
            #                                  , null as vacuum_time_in_sec
            #                                  , current_timestamp() as vacuum_timestamp
            #                                  , '{e}' as error_remark
            #                                                                """

            #         vacuum_summary_df = append_spark_dataframe(vacuum_summary_df, spark.sql(union_query))
            #         continue

            #       if len(path_of_files_to_delete_df.collect()):
            #         size_of_data_to_vacuum = 0       #will record the total size of data vacuumed

            #         for path in path_of_files_to_delete_df.rdd.collect():
            #             file_info = dbutils.fs.ls(path.path)
            #             if len(file_info):
            #               file_info = file_info[-1]
            #             else:
            #               continue
            #             file_size = file_info.size
            #             size_of_data_to_vacuum+=int(file_size)

            #         size_of_data_to_vacuum_in_mb = size_of_data_to_vacuum / (1024 * 1024)   #converting bytes to megabytes

            #         size_of_data_to_vacuum_in_mb = -999         # Commenting out the above code since it is taking too long
            #         union_query = f"""SELECT '{database}' as database
            #                                  , '{table_name}' as table_name
            #                                  , '{str(np.round(size_of_data_to_vacuum_in_mb, 2))}' as vacuummed_data_size_in_mb
            #                                  , '{str(retention_period_in_hour)}' as vacuum_period_in_hours
            #                                  """
            union_query = ""  # delete this after fixing above
            if is_dry_run == False:
                vacuum_start_time = time.time()
                print(f"\nPerforming Vacuum for {database}.{table_name}")
                query = f"VACUUM `{database_name}`.`{table_name}` RETAIN {retention_period_in_hour} HOURS"
                spark.sql(query)
                vacuum_end_time = time.time()
                print(
                    "Time to vacuum: ",
                    int(vacuum_end_time - vacuum_start_time),
                    " seconds",
                )

                union_query += f""", '{str(is_dry_run)}' as is_dry_run
                               , '{str(np.round(vacuum_end_time - vacuum_start_time, 2))}' as vacuum_time_in_sec
                               , current_timestamp() as vacuum_timestamp
                               , null as error_remark"""
            else:
                vacuum_start_time = 0  # Set vacuum_start_time to 0 for dry run
                vacuum_end_time = 0  # Set vacuum_end_time to 0 for dry run
                union_query += f""", '{str(is_dry_run)}' as is_dry_run
                             , '{str(np.round(vacuum_end_time - vacuum_start_time, 2))}' as vacuum_time_in_sec
                             , current_timestamp() as vacuum_timestamp
                             , null as error_remark"""

#        vacuum_summary_df = append_spark_dataframe(vacuum_summary_df, spark.sql(union_query))

# COMMAND ----------

# print("Summary of vacuum task: ")
# print(vacuum_summary_df.show(vacuum_summary_df.count(), truncate=False))

# COMMAND ----------

# aggregate_vacuum_summary_df = vacuum_summary_df.agg({'vacuummed_data_size_in_mb':'sum',
#                                                     'vacuum_time_in_sec':'sum'})

# aggregate_vacuum_summary_df = aggregate_vacuum_summary_df.select(col('sum(vacuummed_data_size_in_mb)').alias('vacuum_data_size_in_mb'),
#                                                                  col('sum(vacuum_time_in_sec)').alias('total_vacuum_time_in_sec')
#                                                                 )
# print("Overall result: ")
# print(aggregate_vacuum_summary_df.show())
