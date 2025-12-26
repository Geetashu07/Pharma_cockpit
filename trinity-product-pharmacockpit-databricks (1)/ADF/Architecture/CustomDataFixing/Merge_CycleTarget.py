# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from delta.tables import DeltaTable
from pyspark.sql import functions as F
from pyspark.sql.window import Window

from pharmacy.config.env import ENVIRONMENT as env

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

catalog = f"trinity_{env}_domain_sales"
schema = "sales_pharma_cockpit_gold"

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("countries", "('GB')")
dbutils.widgets.text("source", "(Newspage_PH)")

countries = dbutils.widgets.get("countries")
source = dbutils.widgets.get("source").strip().replace("(", "").replace(")", "")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def get_cycle_target_mapping():
    server_name = f"jdbc:sqlserver://sqls-trinity-{env}{'-product' if env == 'prod' else ''}-pharma-cockpit-northeurope-01.database.windows.net"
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
                f"SELECT * FROM {table_name} WITH (NOLOCK) WHERE Country in {countries}",
            )
            .option("user", username)
            .option("password", password)
            .load()
        )
        return cycle_target_df
    except ValueError as error:
        print("Connector write failed", error)


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

cycle_target_mapping = get_cycle_target_mapping()
delta_table = DeltaTable.forName(
    spark, f"{catalog}.{schema}.mart_CyclePlanTargetFrequency"
)
dim_cycle = spark.table(f"{catalog}.{schema}.mart_cycle")

required_columns = spark.table(
    f"{catalog}.{schema}.mart_CyclePlanTargetFrequency"
).columns

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

cycle_target_mapping = cycle_target_mapping.withColumns(
    {
        "AssType": F.lit("Segmentation"),
        "AssCd": F.col("Segment"),
        "TargetType": (
            F.when(F.col("Type") == "Frequency", F.lit("F2FVisitTarget")).when(
                F.col("Type") == "Coverage", F.lit("Coverage")
            )
        ),
        "TargetValue": F.col("Value"),
        "date_id": F.to_date(F.col("DateCreated"), "yyyyMMdd"),
        "CreatedDate": F.to_date(F.col("DateCreated"), "yyyyMMdd"),
        "LastModifiedDate": F.to_date(F.col("DateCreated"), "yyyyMMdd"),
        "ETLDate": F.current_timestamp(),
        "SourceFile": F.lit("App Generated"),
        "DQ": F.lit(None),
        "DQR": F.lit(None),
    }
).withColumn(
    "CyclePlanTarget_HashKey",
    F.sha1(
        F.concat_ws(
            "_",
            F.col("CycleId"),
            F.col("AssType"),
            F.col("AssCd"),
            F.col("TargetType"),
        )
    ),
)

cycle_target_mapping = (
    cycle_target_mapping.alias("ctm")
    .join(dim_cycle.alias("dc"), on="CycleId", how="left")
    .select("ctm.*", F.col("dc.Source"), F.col("dc.CycleSrcId"))
    .filter(f"Source = '{source}'")
)

# COMMAND ----------

window_spec = Window.partitionBy("CyclePlanTarget_HashKey").orderBy(F.desc("date_id"))

cycle_target_mapping = (
    cycle_target_mapping.withColumn("row_number", F.row_number().over(window_spec))
    .filter("row_number == 1")
    .drop("row_number")
)

cycle_target_mapping = cycle_target_mapping.select(*required_columns)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

(
    delta_table.alias("delta")
    .merge(
        cycle_target_mapping.alias("source"),
        "delta.CyclePlanTarget_HashKey = source.CyclePlanTarget_HashKey",
    )
    .whenMatchedUpdateAll()
    .whenNotMatchedInsertAll()
    .execute()
)
