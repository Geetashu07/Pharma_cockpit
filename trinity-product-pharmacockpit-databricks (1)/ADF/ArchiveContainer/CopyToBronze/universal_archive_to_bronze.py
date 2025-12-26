# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source_directory", "")
dbutils.widgets.text("target_directory", "")
dbutils.widgets.text("lag", "0,1,2")

# COMMAND ----------

source_directory = dbutils.widgets.get("source_directory")
target_directory = dbutils.widgets.get("target_directory")
lag = dbutils.widgets.get("lag")


# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

# MAGIC %run "../archive_functions"

# COMMAND ----------


def copy_universal_folder(source, target="mnt/salesex-stage/test_universal_target"):
    """
    Args:
      source (string): folder in universal archive
      target (string): target folder for universal data"""

    file_info = get_file_list(source)
    file_count = len(file_info)
    print(f"{file_count} files to transfer.")

    for file in file_info:
        copy_universal_file(file.path, file.name, target=target)


def copy_universal_file(file_path, file_name, target, verbose=True):
    file_attributes = file_name.split("_")
    table = file_attributes[1]
    country = file_attributes[2]
    date = file_attributes[3][:8]
    month = file_attributes[3][:6]

    # tenant_id
    source_name = "Universal"
    tenant_id = source_name + "_" + country

    target_path = (
        target
        + f"/{table}/tenant_id={tenant_id}/month_id={month}/date_id={date}/{file_name}"
    )

    if verbose:
        print(f"Source file: {file_path}")
        print(f"Target: {target_path}")

    result = dbutils.fs.cp(file_path, target_path)
    if verbose:
        print(result)


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

source_list = get_lag_folders(source_directory, lag)

# COMMAND ----------

# MAGIC %md
# MAGIC # Copy

# COMMAND ----------

for source in source_list:
    copy_universal_folder(source=source, target=target_directory)
