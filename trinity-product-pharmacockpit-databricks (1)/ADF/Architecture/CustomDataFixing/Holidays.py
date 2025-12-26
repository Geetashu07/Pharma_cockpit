# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import holidays
import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("countryList", "('PT','ES')", "")
dbutils.widgets.text("source", "(Veeva)", "")
dbutils.widgets.text("environment", "dev", "")

# COMMAND ----------

if dbutils.widgets.get("countryList").lower() == "false":
    dbutils.notebook.exit("Skipping process.")

# remove unneccessary characters, split by the commas and trim of leading and trailing whitespaces
countryList = map(
    lambda x: x.strip(),
    dbutils.widgets.get("countryList")
    .replace("(", "")
    .replace(")", "")
    .replace("'", "")
    .split(","),
)
sourceList = map(
    lambda x: x.strip(),
    dbutils.widgets.get("source").replace("(", "").replace(")", "").split(","),
)
environment = dbutils.widgets.get("environment")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def weekendDays(country):
    # source: https://en.wikipedia.org/wiki/Workweek_and_weekend
    # workweek: Saturday–Wednesday
    if country in ["AF"]:
        return [3, 4]
    # workweek: Saturday–Thursday
    elif country in ["DJ", "IR", "PS", "SO"]:
        return [4]
    # workweek: Sunday–Thursday
    elif country in [
        "BD",
        "DZ",
        "BH",
        "EG",
        "IQ",
        "IL",
        "JO",
        "KW",
        "LY",
        "MV",
        "OM",
        "QA",
        "SA",
        "SD",
        "SY",
        "YE",
        "AE",
    ]:
        return [4, 5]
    # workweek: Monday–Thursday and Saturday
    elif country in ["BN"]:
        return [4, 6]
    # workweek: Sunday–Friday
    elif country in ["NP"]:
        return [5]
    # workweek: Monday–Saturday
    elif country in ["GQ", "HK", "KP", "UG"]:
        return [6]
    # workweek: Monday-Friday
    else:
        return [5, 6]


def weekend(country, x):
    if x.weekday() in weekendDays(country):
        return "Weekend"


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

# select all relevant dates
dates = spark.sql(
    f"select date, datekey from trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.gold_views_dates"
).toPandas()
daysOff = pd.DataFrame(
    columns=[
        "date",
        "datekey",
        "isDayOff",
        "Country",
        "Source",
        "reasonDesc",
        "reasonDesc_LOV",
        "TimeOffDuration",
        "Comment",
    ],
    dtype=object,
)
country_holidays = {}


# COMMAND ----------

# MAGIC %md
# MAGIC # Retrieve Holidays

# COMMAND ----------

for source in sourceList:
    for country in countryList:
        try:
            country_holidays = holidays.CountryHoliday(country)
            # country_holidays = holidays.CountryHoliday(country, state = 'default')
            dates_tmp = dates.copy(deep=True)
            # set day off when country holiday or weekend
            dates_tmp["isDayOff"] = dates_tmp["date"].apply(
                lambda x: x in country_holidays or weekend(country, x) == "Weekend"
            )
            dates_tmp["TimeOffDuration"] = dates_tmp["isDayOff"].apply(
                lambda x: 1 if x else 0
            )
            dates_tmp["Comment"] = dates_tmp["isDayOff"].apply(
                lambda x: "auto" if x else ""
            )
            dates_tmp["reasonDesc"] = dates_tmp["date"].apply(
                lambda x: country_holidays.get(x)
                if (country_holidays.get(x) and weekend(country, x) is None)
                else weekend(country, x)
            )
            dates_tmp["reasonDesc_LOV"] = dates_tmp["date"].apply(
                lambda x: country_holidays.get(x)
                if (country_holidays.get(x) and weekend(country, x) is None)
                else weekend(country, x)
            )
            #       2022-12-12 - condition changed for cases, for which holiday occurs during a weekend. For example 2022-01-01 (New Year) is on Saturday - we want to treat this day as a weekend day; needed for calculations in PowerBi
            #       dates_tmp['reasonDesc'] = dates_tmp['date'].apply(lambda x: country_holidays.get(x) if country_holidays.get(x) else weekend(country,x))
            #       dates_tmp['reasonDesc_LOV'] = dates_tmp['date'].apply(lambda x: country_holidays.get(x) if country_holidays.get(x) else weekend(country,x))
            dates_tmp["Country"] = country
            dates_tmp["Source"] = source
            daysOff = daysOff.append(dates_tmp)
        except Exception as e:
            print("Holidays package:", str(e))


# filter only days off
# daysOff = daysOff[daysOff['TimeOffDuration'] == 1]

spark_df = spark.createDataFrame(daysOff)
spark_df.createOrReplaceTempView("holidays_retrieved")

# print(dates)

# COMMAND ----------

spark.sql(
    """
create or replace temporary view  dedup_holidays_retrieved as
select
  * 
from
  (
    select
      row_number() over (
        partition by (datekey, country, source)
        order by
          timeoffduration desc
      ) as rownum,
      *
    from
      holidays_retrieved
  )
where
  rownum = 1
"""
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

countries = dbutils.widgets.get("countryList")
sources = (
    dbutils.widgets.get("source")
    .replace("(", "('")
    .replace(")", "')")
    .replace(",", "','")
)
query = """MERGE into trinity_{}_domain_sales.sales_pharma_cockpit_gold.pbi_holidays as TGT using
            (select * from dedup_holidays_retrieved) as SRC ON
            SRC.datekey = TGT.datekey AND
            SRC.country = TGT.country AND
            SRC.source = TGT.source AND
            TGT.country in {} AND
            TGT.source in {}
            WHEN MATCHED THEN UPDATE SET * 
            WHEN NOT MATCHED THEN INSERT *""".format(
    environment, countries, sources
)

print(query)
df = spark.sql(query)
