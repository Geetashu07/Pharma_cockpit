from pyspark.sql import DataFrame


def get_dbutils():
    from pyspark.sql import SparkSession

    spark = SparkSession.getActiveSession()
    if spark.conf.get("spark.databricks.service.client.enabled") == "true":
        from pyspark.dbutils import DBUtils

        return DBUtils(spark)
    else:
        import IPython

        return IPython.get_ipython().user_ns["dbutils"]


def csv(df: DataFrame, output_path: str) -> None:
    """
    Writes a Spark DataFrame to a single CSV file in Databricks.

    Args:
        df (DataFrame): The Spark DataFrame to write.
        output_path (str): The final destination path for the single CSV file.
    """
    temp_dir = output_path + "_temp/"
    df.coalesce(1).write.format("csv").mode("overwrite").option("header", True).save(
        temp_dir
    )

    files = get_dbutils().fs.ls(temp_dir)
    csv_file = [file.path for file in files if file.name.startswith("part-")][0]
    get_dbutils().fs.mv(csv_file, output_path)
    get_dbutils().fs.rm(temp_dir, True)
    print(f"CSV file written at: {output_path}")
