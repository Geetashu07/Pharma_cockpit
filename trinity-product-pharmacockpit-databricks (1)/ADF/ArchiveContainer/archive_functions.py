# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime
import re

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def get_directory_content(path):
    """List all file info in a databricks directory recursively.
    Apply list() to returned generator to get list of files.

    Args:
      path (string):  directory path.
      Eg. 'mnt/us-prescriber-landing'

    Returns:
      Generator containing file info of all files in path.
      Fileinfo is an object that contains file name, path
      and size as attributes.
    """

    # For all paths in directory
    for dir_path in dbutils.fs.ls(path):
        # if the path is a file
        if dir_path.isFile():
            # yield the path (yield returns value and continues for loop for other elements in dir_path)
            yield dir_path
        # else if the path is a directory and is not the original path argument
        elif dir_path.isDir() and path != dir_path.path:
            # return all files from that directory and enter the original for loop with that path list.
            yield from get_directory_content(dir_path.path)


def list_generator(generator):
    """Return generated values as list"""
    return list(generator)


def get_file_list(path):
    """Returns list of all files in all subdirectories of path.
    Returns False if file doesnt exist."""

    if file_exists(path):
        generator = get_directory_content(path)
        return list_generator(generator)
    else:
        print(f"PATH DOES NOT EXIST: {path}")
        return []


def file_exists(path):
    """Checks if file exists"""
    try:
        dbutils.fs.ls(path)
        return True
    except Exception as e:
        if "java.io.FileNotFoundException" in str(e):
            return False
        else:
            raise


# COMMAND ----------


def get_lag_folders(source_directory, lag):
    """Create folders from source_diretory and lag"""
    if lag.lower() in ("false", "auto"):
        process = False
    else:
        process = True

    if process:
        # create subfolders corresponding to the lag dates
        lag_list = lag.split(",")
        lag_list = [int(i.strip()) for i in lag_list]
        dates = [
            ((datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%Y%m%d"))
            for i in lag_list
        ]
        months = [i[:6] for i in dates]
        date_list = [
            f"/month_id={month}/date_id={date}" for month, date in zip(months, dates)
        ]
        source_list = [source_directory + date for date in date_list]
    else:
        source_list = [source_directory]

    return source_list


# COMMAND ----------


def move_to_archive(source, target):
    """Move all files in all subdirectories of source to
    target location in subfolders representing the date the
    file is moved.

    Args:
      source (string): directory to take files from.
      target (string): directory to move files to."""

    # create string that will be subfolders of target
    month = datetime.datetime.today().strftime("%Y%m")
    date = datetime.datetime.today().strftime("%Y%m%d")
    date_target = target + f"/month_id={month}/date_id={date}/"

    # get list of file info for all files in all subdirectories of source
    file_info = get_file_list(source)
    file_count = len(file_info)
    print(f"{file_count} files to transfer.")
    logs = []

    for f in file_info:
        source_path = f.path
        target_path = date_target + f.name
        print(f"Transferring... \nSOURCE: {source_path} \nTARGET: {target_path}")
        result = dbutils.fs.mv(f.path, date_target + f.name)
        print(f"FILES TRANSFERRED: {result} \n")
        logs.append(
            [
                f.path,
                f.name,
                target_path,
                str(f.size),
                str(result),
                str(datetime.datetime.now()),
            ]
        )
    print(f"Done.")
    return logs


# COMMAND ----------


def clean_up(path):
    """Removes all empty folders from path if and only if
    there are no files in any subdirectories."""

    file_list = get_file_list(path)
    if file_list == []:
        for folder in dbutils.fs.ls(path):
            dbutils.fs.rm(folder.path, True)
    else:
        raise Exception(f"Files found in {path}, cannot perform clean up.")
