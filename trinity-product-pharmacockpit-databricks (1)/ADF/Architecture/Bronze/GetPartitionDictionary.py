# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("lag", "false", "")
dbutils.widgets.text("tenant", "50032", "")


lag = dbutils.widgets.get("lag")
tenant = dbutils.widgets.get("tenant")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# MAGIC %md
# MAGIC ### Creating partition dictionary to land data
# MAGIC This notebook is used to create a partition dictionary, the partition dictionary is used to determine what segment of data to land for downstream ETL.
# MAGIC
# MAGIC The most common use of this notebook is to convert a lag argument (eg 1,2,3) into specific dates (eg 20201005, 20201004, 20201003).
# MAGIC
# MAGIC Where possible we take advantage of glob feature when determing which files to land.
# MAGIC
# MAGIC As an example when landing 3 months of data we could create three distinct file paths as like 'archive/call/tenant=UM5/month=202010', 'archive/call/tenant=UM5/month=202011' and 'archive/call/tenant=UM5/month=202012'; with this approach we create three dataframes and union them before creating a temporary table (handling errors individually when files do not exist). Using the glob feature we can use regex like features to land the data with a single file path argument, that will only raise an error when all the files identified by the regex do not exist, so for this example we would instead pass the single file path 'archive/call/tenant=UM5/month={20210,202011,202012}'.
# MAGIC
# MAGIC ### Order of precedence
# MAGIC - If lag argument provided (i.e. lag is not 'auto' or 'false'), ignore date and month arguments
# MAGIC - If lag is auto or false, and a date argument is provided, ignore month argument (use date to determine months).
# MAGIC - If lag and date are both auto or false, use the month argument to determine months (date partition not required).
# MAGIC - If lag, date, and month are all auto or false, create partition dictionary containing just tenant.
# MAGIC
# MAGIC ### Arguments
# MAGIC - tenant: mandatory argument, should be a single source (eg UM5, NA1333, 5000073)
# MAGIC - lag: optional (set to false or auto if not used), comma seperated integers for days lag to include, 0=today, 1=yesterday... (eg 0,1,2)
# MAGIC - date: optional (set to false or auto if not used), comma seperate dates in YYYYmmdd format eg 20201010, 20201009
# MAGIC - month: optional (set to false or auto if not used), comma seperate dates in YYYYmm format eg 202010, 202010

# COMMAND ----------

# create empty partition dict
partition_dictionary = {}

# tenant will always be partition 1 i.e. p1
partition_dictionary["p1"] = [tenant]

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Partition Dictionary

# COMMAND ----------

# if lag argument is provided it will be the basis on which dates are determined, date's or months will be ignored

if lag.lower() not in ("false", "auto"):
    lag_list = lag.split(",")
    lag_list = [int(i.strip()) for i in lag_list]
    dates = [
        ((datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%Y%m%d"))
        for i in lag_list
    ]
    months = [i[:6] for i in dates]

    dates = list(set(dates))
    months = list(set(months))

    # convert sets to string
    # remove any white space from stringified set
    partition_dictionary["p2"] = months
    partition_dictionary["p3"] = dates

    # convert dictionary to string
p_dict = str(partition_dictionary)

# exit notebook and pass out p_dict to be consumed downstream
dbutils.notebook.exit('"' + p_dict + '"')
