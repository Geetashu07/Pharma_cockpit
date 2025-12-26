# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from datetime import date

import numpy as np
import pandas as pd
from pandas.tseries import offsets
from pyspark.sql.types import *

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("environment", "")

# COMMAND ----------

environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def create_date_table(start="2010-01-01", end="2030-12-31"):
    df = pd.DataFrame({"Date": pd.date_range(start, end)})
    df["Year"] = df.Date.dt.year
    df["Quarter"] = df.Date.dt.quarter
    df["Month"] = df.Date.dt.month
    df["Week"] = df.Date.dt.weekofyear
    df["WeekDay"] = df.Date.dt.weekday
    df["DayOfWeek"] = df.Date.dt.day_name()
    df["DayOfMonth"] = df.Date.dt.day
    df["DayOfYear"] = df.Date.dt.dayofyear
    df.insert(
        0,
        "DateKey",
        (
            df.Year.astype(str)
            + df.Month.astype(str).str.zfill(2)
            + df.DayOfMonth.astype(str).str.zfill(2)
        ).astype(int),
    )
    df.insert(
        3,
        "YearMonth",
        (df.Year.astype(str) + df.Month.astype(str).str.zfill(2)).astype(int),
    )
    df.insert(
        5,
        "QuarterName",
        (df.Year.astype(str) + " " + df.Quarter.astype(str).str.zfill(2)).astype(str),
    )
    df.insert(
        7,
        "MonthName",
        (df.Year.astype(str) + "-" + df.Month.astype(str).str.zfill(2)).astype(str),
    )
    # df.insert(7, 'WeekName', (df.Year.astype(str) + ' W' + df.Week.astype(str).str.zfill(2) ).astype(str))
    # WeekName logic to handle overlapping weeks
    Month = df["Month"].tolist()
    Week = df["Week"].tolist()
    Year = df["Year"].tolist()
    NewWeekNameList = []
    for m, y, w in zip(Month, Year, Week):
        if w > 50 and m == 1:
            NewWeekNameList.append(str(y - 1) + " W" + str(str(w).zfill(2)))
        else:
            NewWeekNameList.append(str(y) + " W" + str(str(w).zfill(2)))

    df.insert(7, "WeekName", NewWeekNameList)
    df["DaysAgo"] = (pd.to_datetime("now") - df.Date).dt.days
    df["MonthsAgo"] = (
        (pd.to_datetime("now") - df.Date) / np.timedelta64(1, "M")
    ).astype(int)
    df["Workday"] = (df.WeekDay <= 4).astype(int)
    df["CurrentYear"] = (pd.to_datetime("now").year == df.Year).astype(int)
    df["CurrentMonth"] = (pd.to_datetime("now").year == df.Year).astype(int) * (
        pd.to_datetime("now").month == df.Month
    ).astype(int)
    df["MTD"] = (
        (pd.to_datetime("now").year == df.Year).astype(int)
        * (pd.to_datetime("now").month == df.Month).astype(int)
        * (df.DaysAgo > 0).astype(int)
    )
    df["YTD"] = (
        df["CurrentYear"]
        * (
            ((pd.to_datetime("now").month * 100) + pd.to_datetime("now").day)
            >= ((df.Month * 100) + df.DayOfMonth)
        )
    ).astype(int)
    df["IsDeleted"] = False
    #   df["LastModifiedDate"] = pd.to_datetime('now')

    return df


# COMMAND ----------


def end_of_year():
    x = date.today()
    y = str(x.year)
    return y + "-12-31"


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# increment one year, select last day of the year
date_last_day = date.today() + offsets.YearEnd()
date_last_day = date_last_day + offsets.DateOffset(years=1)
date_last_day.date()

# COMMAND ----------

pd_df = create_date_table("2010-01-01", date_last_day)
pd_df.tail()

# COMMAND ----------

# MAGIC %md
# MAGIC # Table Generation

# COMMAND ----------

## Convert into Spark DataFrame

spark_df = spark.createDataFrame(pd_df)

l_bigints = [item[0] for item in spark_df.dtypes if item[1].startswith("bigint")]

for i in range(len(l_bigints)):
    spark_df = spark_df.withColumn(
        l_bigints[i], spark_df[l_bigints[i]].cast(IntegerType())
    )
## Write Frame out as Table
spark_df.write.format("delta").mode("overwrite").option(
    "overwrite", "true"
).saveAsTable(
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_dates"
)
# spark.sql("drop table if exists mart.dates")
# spark.sql("create table mart.dates using delta location '/mnt/salesexecfsdlg2/mart/Curated/Dates'")
