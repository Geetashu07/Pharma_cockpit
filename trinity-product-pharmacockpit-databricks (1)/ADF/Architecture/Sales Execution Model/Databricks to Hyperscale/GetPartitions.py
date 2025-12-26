# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json
from distutils.util import strtobool

# Assigning variables from widgets
import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("Environment", "")
dbutils.widgets.text("IsPartitioned", "")
dbutils.widgets.text("PartitionList1", "")
dbutils.widgets.text("PartitionList2", "")
dbutils.widgets.text("PartitionTable", "mart.partitions")
dbutils.widgets.text("PartitionColumn", "PartitionCode")

isPart = bool(strtobool(dbutils.widgets.get("IsPartitioned")))
partList1 = dbutils.widgets.get("PartitionList1")
partList2 = dbutils.widgets.get("PartitionList2")
partTable = dbutils.widgets.get("PartitionTable")
partCol = dbutils.widgets.get("PartitionColumn")
environment = dbutils.widgets.get("Environment")
if partList1.lower() == "false":
    partList1 = "all"
if (partList2.lower() == "false") or (partList2.lower() == "all"):
    partList2parsed = "all"
else:
    partList2parsed = (
        "('"
        + ("','").join(str(partList2).replace("(", "").replace(")", "").split(","))
        + "')"
    )

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

partTable = (
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_partitions"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


# Get parttiions from PartitionList1 and PartitionList2 (parsed)
def getPartitionCodes(
    IsPartCountry=isPart, PartList1=partList1, PartList2=partList2parsed
):
    if IsPartCountry:
        if PartList2 != "all":
            if PartList1.lower() == "all":
                return spark.sql(
                    f"select p.{partCol} from {partTable} as p where p.PartitionColumn2 is not null "
                )

            elif PartList1.lower() != "all" and PartList2.lower() == "all":
                return spark.sql(
                    f"select p.{partCol} from {partTable} as p where p.PartitionColumn1 in {PartList1} and p.PartitionColumn2 is not null"
                )

            elif PartList1.lower() == "all" and PartList2.lower() != "all":
                return spark.sql(
                    f"select p.{partCol} from {partTable} as p where p.PartitionColumn2 in {PartList2}"
                )

            else:  # (PartList1.lower() != "all" and PartList2.lower() != "all")
                return spark.sql(
                    f"select p.{partCol} from {partTable} as p where p.PartitionColumn1 in {PartList1} and p.PartitionColumn2 in {PartList2}"
                )

        else:
            if PartList1.lower() != "all":
                return spark.sql(
                    f"select p.{partCol} from {partTable} as p where p.PartitionColumn1 in {PartList1}"
                )

            else:  # (PartList1.lower() == "all")
                return spark.sql(f"select p.{partCol} from {partTable} as p")

    else:
        return spark.sql(f"select null {partCol}")


# COMMAND ----------

# MAGIC %md
# MAGIC # Get Partition Dictionary

# COMMAND ----------

# Get partitions and put them in a dicitionary. Place this dictionary as an output variable for further consumption by UpdateGoldData and DatabricksToHyperscale notebooks. Example of an output: "{'PartitionColumn': 'PartitionCode', 'PartitionList': ["02RU","01MY"], 'IsPartitioned': True}"
partList = [
    y
    for x in getPartitionCodes().toPandas().values.tolist()
    for y in x
    if y is not None
]
partDict = dict({"PartitionColumn": partCol})
partDict.update(dict({"PartitionList": str(partList)}))
partDict.update(dict({"IsPartitioned": str(isPart)}))

dbutils.notebook.exit(json.dumps(partDict))
