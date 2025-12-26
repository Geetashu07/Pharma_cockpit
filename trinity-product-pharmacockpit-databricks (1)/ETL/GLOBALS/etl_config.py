"""This module creates global variables to be used in ETL processes."""

import IPython

from pharmacy.config.env import ENVIRONMENT as env

# create spark and dbutils object
spark = IPython.get_ipython().user_ns["spark"]
dbutils = IPython.get_ipython().user_ns["dbutils"]

# initialize global variables
CATALOG = f"trinity_{env}_domain_sales"
CONFIG_SCHEMA = "sales_pharma_cockpit_config"

# etl configuration tables
ETL_CONFIG = f"{CATALOG}.{CONFIG_SCHEMA}.etl_etl"
LAND_CONFIG = f"{CATALOG}.{CONFIG_SCHEMA}.etl_landdata"
LAND_RENAME_COLUMN_CONFIG = f"{CATALOG}.{CONFIG_SCHEMA}.etl_landrenamecolumn"
SQL_CONFIG = f"{CATALOG}.{CONFIG_SCHEMA}.etl_sqlprocess"
