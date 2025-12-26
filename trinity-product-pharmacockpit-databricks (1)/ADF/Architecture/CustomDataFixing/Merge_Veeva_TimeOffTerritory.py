# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import datetime
import math
from ast import literal_eval

import pandas as pd
from dateutil.parser import *
from dateutil.rrule import *
from pyspark.sql.types import *

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source", "")
dbutils.widgets.text("countries", "")
dbutils.widgets.text("environment", "dev")
source = dbutils.widgets.get("source")
countries = dbutils.widgets.get("countries")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

if "Veeva" not in source:
    dbutils.notebook.exit("Veeva only process")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def leval(string):
    """Function that is used to convert string 'False' to python boolean variable False"""
    try:
        return literal_eval(string)
    except:
        return string


def to_integer(dt_time):
    return 10000 * dt_time.year + 100 * dt_time.month + dt_time.day


convdate = lambda x: to_integer(x)


def convint2date(dt):
    return datetime.datetime.strptime(str(dt), "%Y%m%d")


def dothelist(x, y):
    if float(x) == 0:
        x = 1
    return list(
        map(
            convdate,
            list(
                rrule(
                    DAILY,
                    count=math.ceil(float(x)),
                    byweekday=(MO, TU, WE, TH, FR, SA, SU),
                    dtstart=convint2date(y),
                )
            ),
        )
    )


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

if "(" not in source:
    source = "('" + source + "')"
if "," in source:
    source = [i.strip() for i in leval(source).strip("(").strip(")").split(",")]
    source = str(tuple([i for i in source if "Veeva" in i])).replace(",)", ")")
if "(" in source and "," not in source:
    source = "('" + str(leval(source).strip("(").strip(")")) + "')"

# COMMAND ----------

data = spark.sql(
    """
select 
TOTId AS TOTId,
TOTSrcId AS TOTSrcId,
SalesRepId AS SalesRepId,
SalesRepSrcId AS SalesRepSrcId,
cast(null as String) AS SalesTerritoryId,
cast(null as String) AS SalesTerritorySrcId,
TimeOffDate AS TimeOffDate,
Country AS Country,
Source AS Source,
SourceFile AS SourceFile,
IsDeleted AS IsDeleted,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
current_timestamp() AS ETLDate,
cast(null as STRING) AS CycleId,
cast(null as STRING) AS CycleSrcId,
cast(null as STRING) AS ReasonCode,
ReasonDesc_LOV AS ReasonDesc,
TimeOffDesc AS TimeOffDesc,
case when (TimeOffDesc = 'Hourly') then TimeOffDuration when (TimeOffDesc ='AM Off' or TimeOffDesc = 'PM Off') then 0.5 when (TimeOffDesc ='All Day') then 1 when (instr(TimeOffDesc," ")>0) then left(TimeOffDesc,instr(TimeOffDesc," ")-1) end as TimeOffDuration,
HoursOff as HoursOff,
Comment AS Comment,
TimeOffDateKey AS TimeOffDateKey,
Status_LOV AS Status,
UserTerritoryId

from trinity_{0}_domain_sales.sales_pharma_cockpit_gold.mart_veeva_timeoffterritory where Source IN {1} and Country in {2}
""".format(
        environment, source, countries
    )
).toPandas()

print(data)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

data["workdays"] = list(map(dothelist, data["TimeOffDuration"], data["TimeOffDateKey"]))

data_2 = data.copy()

data_2 = (
    data_2.workdays.apply(pd.Series)
    .merge(data_2, right_index=True, left_index=True)
    .drop(["workdays"], axis=1)
)

data_2 = (
    pd.melt(
        data_2,
        id_vars=[
            "TOTId",
            "TOTSrcId",
            "SalesRepId",
            "SalesRepSrcId",
            "SalesTerritoryId",
            "SalesTerritorySrcId",
            "TimeOffDate",
            "Country",
            "Source",
            "SourceFile",
            "IsDeleted",
            "CreatedDate",
            "LastModifiedDate",
            "ETLDate",
            "CycleId",
            "CycleSrcId",
            "ReasonCode",
            "ReasonDesc",
            "TimeOffDesc",
            "TimeOffDuration",
            "HoursOff",
            "Comment",
            "TimeOffDateKey",
            "Status",
            "UserTerritoryId",
        ],
        value_name="Dates",
    )
    .drop("variable", axis=1)
    .dropna(subset=["Dates"])
)
data_2["TimeOffDateKey"] = list(map(lambda x: int(x), data_2["Dates"]))
data_2["TimeOffDuration"] = list(
    map(lambda x: 1 if float(x) > 1 else float(x), data_2["TimeOffDuration"])
)
data_2["TOTId"] = data_2["TOTId"] + "_" + data_2["TimeOffDateKey"].astype(str)
data_2["TimeOffDate"] = list(
    map(
        lambda x: str(x)[:4] + "-" + str(x)[4:6] + "-" + str(x)[6:8],
        data_2["TimeOffDateKey"],
    )
)
data_2 = data_2.drop("Dates", axis=1)

# COMMAND ----------


df = spark.createDataFrame(
    data_2,
    StructType(
        [
            StructField("TOTId", StringType(), True),
            StructField("TOTSrcId", StringType(), True),
            StructField("SalesRepId", StringType(), True),
            StructField("SalesRepSrcId", StringType(), True),
            StructField("SalesTerritoryId", StringType(), True),
            StructField("SalesTerritorySrcId", StringType(), True),
            StructField("TimeOffDate", StringType(), True),
            StructField("Country", StringType(), True),
            StructField("Source", StringType(), True),
            StructField("SourceFile", StringType(), True),
            StructField("IsDeleted", BooleanType(), True),
            StructField("CreatedDate", TimestampType(), True),
            StructField("LastModifiedDate", TimestampType(), True),
            StructField("ETLDate", TimestampType(), False),
            StructField("CycleId", StringType(), True),
            StructField("CycleSrcId", StringType(), True),
            StructField("ReasonCode", StringType(), True),
            StructField("ReasonDesc_LOV", StringType(), True),
            StructField("TimeOffDesc", StringType(), True),
            StructField("TimeOffDuration", DoubleType(), True),
            StructField("HoursOff", DoubleType(), True),
            StructField("Comment", StringType(), True),
            StructField("TimeOffDateKey", IntegerType(), True),
            StructField("Status_LOV", StringType(), True),
            StructField("UserTerritoryId", StringType(), True),
        ]
    ),
)
df = df.replace(float("nan"), None)
df.createOrReplaceTempView("temp_veeva_timeoffterritory")

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

spark.sql(
    "delete from trinity_{0}_domain_sales.sales_pharma_cockpit_gold.mart_timeoffterritory where Source in {1} and Country in {2} and TOTSrcId in (select TOTSrcId from temp_veeva_timeoffterritory)".format(
        environment, source, countries
    )
)

# COMMAND ----------


spark.sql(
    "INSERT INTO trinity_{0}_domain_sales.sales_pharma_cockpit_gold.mart_timeoffterritory  (SELECT  `TOTId` , `TOTSrcId` ,`SalesRepId` , `SalesRepSrcId` , `Country`, `Source`, `Comment`, `CreatedDate`, `ReasonCode`, NULL, `ReasonDesc_LOV` , NULL, `Status_LOV` , `TimeOffDate`, `TimeOffDateKey`, `TimeOffDesc`, `TimeOffDuration` , `HoursOff` , `ETLDate`, `IsDeleted`, `LastModifiedDate`, `SourceFile` ,null, null from temp_veeva_timeoffterritory )".format(
        environment, source, countries
    )
)
