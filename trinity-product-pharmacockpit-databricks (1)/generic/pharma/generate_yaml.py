# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source_table_name", "")
dbutils.widgets.text("target_table_name", "")
dbutils.widgets.dropdown("skip_dtype_recommendations", "True", ["True", "False"])

# COMMAND ----------

source_table_name = dbutils.widgets.get("source_table_name")
target_table_name = dbutils.widgets.get("target_table_name")
skip_dtype_recommendations = dbutils.widgets.get("skip_dtype_recommendations") == "True"

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import yaml
from functools import reduce
import numpy as np
from typing import Dict

from pharma.env.env import CatalogManager
from pharma import Datasource
from pharma.logging import Logger

from pyspark.sql.connect import functions as F, types as T
from pyspark.sql.connect.dataframe import DataFrame

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

schema = "sales_pharma_cockpit_gold"

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def suggest_datatype_for_column(df, col_name):
    sample = (
        df.select(F.col(col_name)).dropna().distinct().orderBy(F.rand()).limit(1000)
    )
    dtype = [f.dataType for f in df.schema.fields if f.name == col_name][0]

    if sample.isEmpty():
        return dtype.typeName()

    if isinstance(dtype, T.BooleanType):
        suggested = "boolean"
    elif isinstance(dtype, T.DateType):
        suggested = "date"
    elif isinstance(dtype, T.TimestampType):
        suggested = "timestamp"
    elif isinstance(dtype, T.IntegerType):
        min_val, max_val = (
            sample.agg({col_name: "min"}).first()[0],
            sample.agg({col_name: "max"}).first()[0],
        )
        if min_val is not None and max_val is not None:
            if -128 <= min_val <= max_val <= 127:
                suggested = "tinyint"
            elif -32768 <= min_val <= max_val <= 32767:
                suggested = "smallint"
            elif -2147483648 <= min_val <= max_val <= 2147483647:
                suggested = "int"
            else:
                suggested = "bigint"
        else:
            suggested = "int"
    elif isinstance(dtype, T.LongType):
        min_val, max_val = (
            sample.agg({col_name: "min"}).first()[0],
            sample.agg({col_name: "max"}).first()[0],
        )
        if min_val is not None and max_val is not None:
            if -128 <= min_val <= max_val <= 127:
                suggested = "tinyint"
            elif -32768 <= min_val <= max_val <= 32767:
                suggested = "smallint"
            elif -2147483648 <= min_val <= max_val <= 2147483647:
                suggested = "int"
            else:
                suggested = "bigint"
        else:
            suggested = "bigint"
    elif isinstance(dtype, T.FloatType):
        suggested = "float"
    elif isinstance(dtype, T.DoubleType):
        suggested = "double"
    elif isinstance(dtype, T.DecimalType):
        suggested = "decimal"
    elif isinstance(dtype, T.StringType):
        vals = [r[0] for r in sample.limit(1000).collect() if r[0] is not None]
        if (
            all(str(v).lower() in ("true", "false", "0", "1") for v in vals if v != "")
            and vals
        ):
            suggested = "boolean"
        else:
            try:
                int_vals = [int(v) for v in vals]
                min_val, max_val = min(int_vals), max(int_vals)
                if -128 <= min_val <= max_val <= 127:
                    suggested = "tinyint"
                elif -32768 <= min_val <= max_val <= 32767:
                    suggested = "smallint"
                elif -2147483648 <= min_val <= max_val <= 2147483647:
                    suggested = "int"
                else:
                    suggested = "bigint"
            except:
                try:
                    float_vals = [float(v) for v in vals]
                    if all("." in str(v) for v in vals):
                        suggested = "double"
                    else:
                        suggested = "float"
                except:
                    from dateutil.parser import parse

                    try:
                        _ = [parse(v) for v in vals]
                        if all(len(str(v)) <= 10 for v in vals):
                            suggested = "date"
                        else:
                            suggested = "timestamp"
                    except:
                        suggested = "string"
    else:
        suggested = "string"

    # Validation logic on the entire df
    original_distinct = df.select(col_name).dropna().distinct().count()
    try:
        casted_distinct = (
            df.select(F.col(col_name).cast(suggested)).dropna().distinct().count()
        )
    except Exception:
        casted_distinct = -1  # force fallback to original type if cast fails

    if casted_distinct != original_distinct:
        return dtype.typeName()
    
    return suggested

# COMMAND ----------

def get_table_info(table_name, suggested_types: Dict[str, str]):
    describe_df = (
        spark.sql(
            f"DESCRIBE EXTENDED {CatalogManager.sales_catalog.get_qualified_name(schema, table_name)}"
        )
        .withColumnRenamed("col_name", "name")
        .toPandas()
    )

    # Find the index of the first row where all columns are empty strings
    empty_row_idx = np.where(describe_df.apply(lambda row: all(row == ""), axis=1))[0]
    if len(empty_row_idx) > 0:
        result_df = describe_df.iloc[: empty_row_idx[0]]
    else:
        result_df = describe_df

    # Remove comment when not available
    info = result_df.to_dict(orient="records")
    for col_info in info:
        if not col_info["comment"]:
            del col_info["comment"]
        col_info["data_type"] = suggested_types.get(col_info["name"], col_info["data_type"])

    return info

# COMMAND ----------

# MAGIC %md
# MAGIC # Generate YAML

# COMMAND ----------

# DBTITLE 1,Run Heuristics to determine data types
df = CatalogManager.sales_catalog.get_dataframe(schema, source_table_name)

if not skip_dtype_recommendations:
    # Take upto 100K rows for determining data types
    print("Collecting samples per datasource for running heuristics on data type")

    total_rows = df.count()
    total_sources = df.select("Source").distinct().count()
    sample_limit = 100000
    sample_limit_per_source = round(sample_limit / total_sources)

    if total_rows > sample_limit:
        dfs = []
        for datasource in Datasource:
            dfs.append(df.filter(f"Source = '{datasource.gold_value}'").limit(sample_limit_per_source))
        df = reduce(DataFrame.unionAll, dfs)

    df.cache()
    df.count()

suggested_types_compare = []
suggested_types = {}
for field in df.schema.fields:
    if not skip_dtype_recommendations:
        recommendation = suggest_datatype_for_column(df, field.name)
    else:
        recommendation = None
    suggested_types[field.name] = recommendation or field.dataType.simpleString()
    suggested_types_compare.append(
        (
            field.name,
            field.dataType.simpleString(),
            recommendation,
        )
    )

# COMMAND ----------

# DBTITLE 1,Review suggestions
if not skip_dtype_recommendations:

    # Review cases where suggestions are different from original data type
    display(
        spark.createDataFrame(
            suggested_types_compare, ["name", "data_type", "suggested_data_type"]
        )
        .withColumn("is_same", F.col("data_type") == F.col("suggested_data_type"))
        .filter("not is_same")
    )

    # Display 5 samples for columns where suggested data type is different than original
    diff_cols = [name for name, orig, sugg in suggested_types_compare if orig != sugg]
    for col in diff_cols:
        display(df.select(col).distinct().limit(5).withColumnRenamed(col, f"{col}_sample"))

# COMMAND ----------

# MAGIC %md
# MAGIC # Make sure to review the above suggestions thoroughly before using the generated yaml

# COMMAND ----------

config = {
    target_table_name: {"columns": get_table_info(source_table_name, suggested_types)}
}

print(yaml.dump(config, default_flow_style=False, sort_keys=False))

# COMMAND ----------


