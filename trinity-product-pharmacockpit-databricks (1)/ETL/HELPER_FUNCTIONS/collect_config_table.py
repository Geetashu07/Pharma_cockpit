import IPython

from ETL.GLOBALS.etl_config import spark

# unhash if required to create spark instance in this module
# spark = IPython.get_ipython().user_ns["spark"]


def collect_configurations(config_table):
    """Collects coniguration asset from source and returns as pandas dataframe.

    Args:
        config_table (string): A sql table name

    Returns:
        config_table: pandas dataframe
    """

    config_table = spark.sql("SELECT * FROM {}".format(config_table)).toPandas()

    return config_table
