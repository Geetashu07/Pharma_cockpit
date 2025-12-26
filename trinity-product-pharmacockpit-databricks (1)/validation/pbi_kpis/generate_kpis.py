# Databricks notebook source
# MAGIC %md
# MAGIC ## Imports

# COMMAND ----------

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from kpi_definitions import get_kpi_defintions
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC ## Constants

# COMMAND ----------

sales_catalog = "trinity_prod_domain_sales"
gold_schema = "sales_pharma_cockpit_gold"

namespace = f"{sales_catalog}.{gold_schema}"

# COMMAND ----------

month_num = {
    "Jan": "01",
    "Feb": "02",
    "Mar": "03",
    "Apr": "04",
    "May": "05",
    "Jun": "06",
    "Jul": "07",
    "Aug": "08",
    "Sep": "09",
    "Oct": "10",
    "Nov": "11",
    "Dec": "12",
}

countries = [
    row[0]
    for row in spark.sql(
        f"SELECT DISTINCT CountryName FROM {namespace}.pbi_views_countrypartitions ORDER BY CountryName"
    ).collect()
]

kpi_list = [
    "active_sales_reps",
    "universe",
    "account_visited",
    "unique_visits",
    "visits_with_orders",
    "orders_net",
    "days_in_field",
    "detailed_visits",
    "avg_orders_net",
    "avg_orders_quantity",
    "customers_with_orders",
    "percentage_visible_distribution_msl",
    "customers_with_MSL_check",
    "customers_with_detailing",
    "detailings",
    "total_detailing_duration_min",
    "Orders",
    "orders_gross",
    "unique_msl_visits",
    "unique_customer_visits",
    "sellin_distribution_msl_percentage",
    "percentage_stock_distribution_MSL",
    "percentage_visible_msl",
    "frequency_target",
    "coverage_vs_universe",
    "visits_per_day",
    "frequency",
    "percentage_detailed_calls",
    "percentage_strike_rate",
    "percentage_customers_with_orders",
    "percentage_detailed_visits",
    "percentage_visited_customers_with_orders",
    "percentage_customers_with_detailing",
    "percentage_average_detailing_duration",
    "percentage_discount",
    "percentage_visits_with_msl_check",
    "percentage_customers_with_msl_check",
]

# COMMAND ----------

# MAGIC %md
# MAGIC ## Functions

# COMMAND ----------


def get_latest_selected_month(year, months):
    selected_year = int(year)
    selected_months = months

    # Current month and year
    current_year = datetime.now().year
    current_month = datetime.now().month

    # Convert month names to numeric values (assuming a mapping exists)
    selected_months_numeric = [month_num[m] for m in selected_months]

    months = list(month_num.values()) if not selected_months else selected_months

    if current_year == selected_year and len(months) == 12:
        latest_month = current_month
    elif current_year > selected_year and len(months) == 12:
        latest_month = 12
    elif current_year >= selected_year and 1 <= len(months) < 12:
        latest_month = max(months)

    return latest_month


# COMMAND ----------


def create_cycle_target_view():
    server_name = "jdbc:sqlserver://sqls-trinity-prod-product-pharma-cockpit-northeurope-01.database.windows.net"
    database_name = "rbsalesexecpowerapps01"
    url = server_name + ";" + "databaseName=" + database_name + ";"

    table_name = "dbo.cycletarget"
    username = "powerapps_user"
    password = dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass")
    try:
        cycle_target_df = (
            spark.read.format("com.microsoft.sqlserver.jdbc.spark")
            .option("url", url)
            .option(
                "query",
                f"SELECT * FROM {table_name} WITH (NOLOCK)",
            )
            .option("user", username)
            .option("password", password)
            .load()
        )
        cycle_target_df.createOrReplaceTempView("FACT_CycleTarget")
    except ValueError as error:
        print("Connector write failed", error)


# COMMAND ----------


# Function to safely run each query and track success/failure
def run_query_with_handling(kpi_name, query):
    try:
        df = spark.sql(query)
        print(f"[SUCCESS] KPI: {kpi_name}")
        return kpi_name, df, None
    except Exception as e:
        print(f"[ERROR] KPI: {kpi_name} failed with error: {e}")
        return kpi_name, None, str(e)


def execute_kpis_in_parallel(kpi_definitions, max_workers=8):
    results = {}
    errors = {}

    with ThreadPoolExecutor(max_workers=2 * os.cpu_count()) as executor:
        future_to_kpi = {
            executor.submit(run_query_with_handling, kpi, query): kpi
            for kpi, query in kpi_definitions.items()
        }

        for future in as_completed(future_to_kpi):
            kpi_name = future_to_kpi[future]
            try:
                kpi_name, df, error = future.result()
                if error:
                    errors[kpi_name] = error
                else:
                    results[kpi_name] = df
            except Exception as e:
                errors[kpi_name] = str(e)

    return results, errors


def run_kpis(kpi_definitions):
    # Run all KPIs and track success/failure
    results_dict, error_dict = execute_kpis_in_parallel(kpi_definitions)

    # Handle errors
    if error_dict:
        print("\n⚠️ Failed KPIs:")
        for kpi, err in error_dict.items():
            print(f"❌ {kpi}: {err}")
    else:
        print("\n✅ All KPIs ran successfully!")

    # Display each DataFrame separately
    for kpi_name, df in results_dict.items():
        print(f"\nDisplaying results for KPI: {kpi_name}")
        df.display()


# COMMAND ----------

# MAGIC %md
# MAGIC ## Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "year", "2025", ["2025", "2024", "2023", "2022", "2021", "2020"]
)
dbutils.widgets.dropdown("country", "GREAT BRITAIN", countries)
dbutils.widgets.multiselect(
    "aggregate_by", "None", ["None", "Cycles", "Classification", "AreaManager"]
)
dbutils.widgets.multiselect("month", "All", ["All"] + list(month_num.keys()))

dbutils.widgets.multiselect("kpi", "All", ["All"] + kpi_list)

year = dbutils.widgets.get("year")
country = dbutils.widgets.get("country")
aggregate_by = [
    col.strip()
    for col in dbutils.widgets.get("aggregate_by").split(",")
    if col.strip() != "None"
]
user_requested_kpis = [
    kpi for kpi in dbutils.widgets.get("kpi").split(",") if kpi != "All"
]

months = [
    month.strip() for month in dbutils.widgets.get("month").split(",") if month != "All"
]

latest_selected_month = get_latest_selected_month(year, months)

agg_by_cols = (
    (["cyclename_ext"] if "Cycles" in aggregate_by else [])
    + (["Classification"] if "Classification" in aggregate_by else [])
    + (["AreaManager"] if "AreaManager" in aggregate_by else [])
)

create_cycle_target_view()

required_kpi_definitions = get_kpi_defintions(
    namespace,
    country,
    year,
    months,
    latest_selected_month,
    agg_by_cols,
    user_requested_kpis,
)

# COMMAND ----------

run_kpis(required_kpi_definitions)
