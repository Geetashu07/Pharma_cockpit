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


def copy_cegedim_file(file_path, file_name, target="/mnt/bronze/iqvia46", verbose=True):
    """Moves files from path to destination.

    This function contais regex specific to cegedim that will generate a file destination based
    on the source file name and transfer files accordingly.

    Args:
      file_path: path of source file, eg '/mnt/imscegedimftp-dev/202108/20210817/RB_IMSHC_3D_500016_FULL_20210817153803.txt'
      file_name: name of source file eg 'RB_IMSHC_3D_500016_FULL_20210817153803.txt.gz'
      target: destination root folder eg '/mnt/bronze/iqvia46'
    """

    # determine month and date attributed to file using regex to parse timestamp
    file_time_stamp = re.compile(r"_(\d{14})\.").search(file_name).groups()[0]
    month, date = file_time_stamp[:6], file_time_stamp[:8]

    # determine tenant of file
    tenant = re.compile(r"_(\d{6})\_").search(file_name).groups()[0]

    # determine file staging object name
    staging_object = file_name[: (re.search(r"_(\d{6})\_", file_name).start())].replace(
        "RB_IMSHC_", ""
    )

    # create file destination path and name
    target_path = f"{target}/{staging_object}/tenant_id={tenant}/month_id={month}/date_id={date}/{file_name}"

    # verbose options should configure what to print
    if verbose:
        print(f"Source file: {file_path}")
        print(f"Target: {target_path}")
    result = dbutils.fs.cp(file_path, target_path)
    if verbose:
        print(result)


def copy_cegedim_folder(source, target="/mnt/bronze/iqvia46"):
    """Copy cegedim archive folder to target.

    Args:
      source (string): folder in cegedim archive
      target (string): target folder for cegedim data"""

    file_info = get_file_list(source)
    file_count = len(file_info)
    print(f"{file_count} files to transfer.")

    for file in file_info:
        copy_cegedim_file(file.path, file.name, target=target)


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
    copy_cegedim_folder(source=source, target=target_directory)
