# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os
from datetime import datetime

from pyspark.sql import functions as F
from pyspark.sql.window import Window as W

from pharma import (
    CountryCode,
    Datasource,
    Usecase,
    DataSubDomain,
    Layer,
    ReadStrategy,
    RefreshMode,
    WriteStrategyMode,
)
from pharma.config.lakehouse import LakehouseConfig
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

# dbutils.widgets.dropdown(
#     "refresh_mode", RefreshMode.INCREMENTAL.value, RefreshMode.values()
# )
dbutils.widgets.dropdown(
    "datasource", Datasource.NEWSPAGE_PH.value, Datasource.values()
)
dbutils.widgets.multiselect(
    "country_code", CountryCode.GREAT_BRITAIN.value, ["ALL", *CountryCode.values()]
)

# COMMAND ----------

datasource = Datasource(dbutils.widgets.get("datasource"))
country_codes = dbutils.widgets.get("country_code").split(",")

if "ALL" in country_codes or country_codes == "":
    country_codes = CountryCode.values()

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def get_hierarchy(df):
    levels = [df.alias(f"lvl_{i}") for i in range(1, 9)]

    join_cond = [
        (
            (levels[i - 1]["SalesRepSrcId"] == levels[i]["ManagerSrcId"])
            & (levels[i - 1]["Country"] == levels[i]["Country"])
        )
        for i in range(1, 8)
    ]

    filter_conditions = (levels[0]["is_latest"]) & (levels[0]["ManagerSrcId"].isNull())

    # For levels 2 to 8
    for i in range(1, 8):
        filter_conditions &= (levels[i]["is_latest"]) | levels[i]["is_latest"].isNull()

    hier_df = (
        levels[0]
        .join(levels[1], join_cond[0], "left")
        .join(levels[2], join_cond[1], "left")
        .join(levels[3], join_cond[2], "left")
        .join(levels[4], join_cond[3], "left")
        .join(levels[5], join_cond[4], "left")
        .join(levels[6], join_cond[5], "left")
        .join(levels[7], join_cond[6], "left")
        .filter(filter_conditions)
        .selectExpr(
            *[f"lvl_{i}.SalesRepId as lvl_{i}_salesrepid" for i in range(1, 9)],
            *[f"lvl_{i}.DisplayName as lvl_{i}_salesrep" for i in range(1, 9)],
            "lvl_1.Source as Source",
            "lvl_1.Country as Country",
        )
    )

    union_dfs = []
    for i in range(1, 9):
        select_exprs = [
            f"lvl_{j}_salesrep" if j <= i else F.lit(None).alias(f"lvl_{j}_salesrep")
            for j in range(1, 9)
        ]
        union_df = (
            hier_df.filter(F.col(f"lvl_{i}_salesrepid").isNotNull())
            .select(
                F.col(f"lvl_{i}_salesrepid").alias("salesrepid"),
                *select_exprs,
                "Country",
                "Source",
            )
            .distinct()
        )
        union_dfs.append(union_df)

    final_hier_df = union_dfs[0].unionByName(union_dfs[1], allowMissingColumns=True)
    for union_df in union_dfs[2:]:
        final_hier_df = final_hier_df.unionByName(union_df, allowMissingColumns=True)

    return final_hier_df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

notebook_name = os.path.basename(
    dbutils.notebook.entry_point.getDbutils()
    .notebook()
    .getContext()
    .notebookPath()
    .get()
)
logger = Logger(notebook_name)

write_mode = WriteStrategyMode.REPLACE_WHERE
replace_condition = (
    f"Source = '{datasource.gold_value}' and Country in ({str(country_codes)[1:-1]})"
)

country_filter_expression = (
    F.col("country_code").isin(country_codes) if country_codes else F.lit(True)
)

target_entity_id = notebook_name
target_entity_manager = EntityManager(
    lakehouse_id=Usecase.COCKPIT,
    entity_id=target_entity_id,
    layer_id=Layer.GOLD,
)
target_rows = target_entity_manager.entity_reader.read()

if not target_rows:
    write_mode = WriteStrategyMode.OVERWRITE

# Mapping of datasource main entity
match datasource:
    case Datasource.NEWSPAGE_PH:
        source_entity_id = "dim_salesman_history"
    case Datasource.NEWSPAGE_HC:
        source_entity_id = "rb01_salesman_history"
    case Datasource.CEGEDIM:
        source_entity_id = ""
    case Datasource.UNIVERSAL:
        source_entity_id = "dim_sales_rep_history"
    case Datasource.VEEVA:
        source_entity_id = "sales_rep_history"
    case _:
        dbutils.notebook.exit(
            f"Cannot build entity for {datasource.name} as there is no corresponding entity in silver layer"
        )
source_entity_manager = EntityManager(
        lakehouse_id=datasource,
        entity_id=source_entity_id,
        layer_id=Layer.SILVER,
    )
source_df = source_entity_manager.entity_reader.read()

logger.info(f"Applying filter expression {country_filter_expression}")
source_df = source_df.filter(country_filter_expression)

if source_df.isEmpty():
    dbutils.notebook.exit("No new records")


# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# DBTITLE 1,Newspage_PH transformations
if datasource == Datasource.NEWSPAGE_PH:
    source_df = source_df.filter("is_latest")
    df = source_df.withColumnsRenamed(
        {
            "sales_rep_code": "SalesRepSrcId",
            "country_code": "Country",
            "partner_code": "Channel_LOV",
            "sales_rep_name": "Username",
            "sales_rep_type": "SalesTeamName_LOV",
            "salesman_status": "SalesRepStatus_LOV",
            "manager_code": "ManagerSrcId",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )
    df = df.withColumns(
        {
            "FirstName": F.element_at(F.split(F.col("Username"), " "), 1),
            "LastName": F.element_at(F.split(F.col("Username"), " "), -1),
            "DisplayName": F.col("Username"),
            "SalesRepProfile_LOV": F.col("SalesTeamName_LOV"),
            "ManualTeamOverride_LOV": F.lit(None),
        }
    )

# COMMAND ----------

# DBTITLE 1,Newspage_HC transformations
if datasource == Datasource.NEWSPAGE_HC:
    source_df = source_df.filter("is_latest")
    df = source_df.withColumnsRenamed(
        {
            "sales_rep_code": "SalesRepSrcId",
            "country_code": "Country",
            "partner_name": "Channel_LOV",
            "sales_rep_name": "Username",
            "sales_rep_type": "SalesTeamName_LOV",
            "salesman_status": "SalesRepStatus_LOV",
        }
    )
    df = df.withColumns(
        {
            "ManagerSrcId": F.lit(None),
            "DisplayName": F.col("Username"),
            "SalesRepProfile_LOV": F.col("SalesTeamName_LOV"),
        }
    )

# COMMAND ----------

# DBTITLE 1,Cegedim Transformations
if datasource == Datasource.CEGEDIM:
    df = source_df.withColumnsRenamed()

# COMMAND ----------

# DBTITLE 1,Universal Transformations
if datasource == Datasource.UNIVERSAL:
    
    source_df = source_df.filter("is_latest")
    df = source_df.withColumnsRenamed(
        {
            "sales_rep_src_id": "SalesRepSrcId",
            "country_code": "Country",
            "user_name": "UserName",
            "display_name": "DisplayName",
            "channel": "Channel_LOV",
            "sales_team_name": "SalesTeamName_LOV",
            "sales_rep_profile": "SalesRepProfile_LOV",
            "sales_rep_status": "SalesRepStatus_LOV",
            "sales_rep_role": "SalesRepRole_LOV",
            "manager_src_id": "ManagerSrcId",
            "is_latest": "is_latest",
        }
    )

    df = df.withColumn("Source", F.lit(datasource.gold_value))

    df = df.withColumn("ManualTeamOverride_LOV", F.col("DisplayName"))

    df = df.withColumn(
        "SalesRepId",
        F.concat_ws("_", F.col("Source"), F.col("Country"), F.col("SalesRepSrcId")),
    ).withColumn(
        "ManagerId",
        F.concat_ws("_", F.col("Source"), F.col("Country"), F.col("ManagerSrcId")),
    )    
    df = df.withColumn(
            "ManualTeamOverride_LOV", F.col("DisplayName")
    )

# COMMAND ----------

# DBTITLE 1,Veeva Transformations
if datasource == Datasource.VEEVA:

    df = source_df.withColumnsRenamed(
        {
            "id": "SalesRepSrcId",
            "country_code": "Country",
            "line_of_business": "Channel_LOV",
            "user_name": "UserName",
            "name": "DisplayName",
            # "": "SalesRep",
            "division": "SalesTeamName_LOV",
            "profile_name": "SalesRepProfile_LOV",
            "is_active": "SalesRepStatus_LOV",
            "manager_id": "ManagerSrcId",
        }
    )
    df = df.withColumn(
            "ManualTeamOverride_LOV", F.col("DisplayName")
    )

# COMMAND ----------

# DBTITLE 1,Common Transformations
df = df.withColumn("Source", F.lit(datasource.gold_value))

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.rename_columns(df)
df = target_entity_manager.entity_transformer.add_partition_code(df)
df = target_entity_manager.entity_transformer.derive_columns(df)

# COMMAND ----------

# DBTITLE 1,Add Sales Rep Levels
if datasource == Datasource.VEEVA:
    hier_df = get_hierarchy(df)
    df = (
        df.filter("is_latest").alias("df")
        .join(hier_df.alias("hier"), on="SalesRepId", how="left")
        .selectExpr(
            "df.*",
            """
        CASE
            WHEN df.Country = 'PT' THEN hier.lvl_2_salesrep
            WHEN df.Country in ('ES', 'US') THEN hier.lvl_3_salesrep
        END
            AS SalesRep
        """,
            """
        CASE
            WHEN df.Country = 'PT' THEN hier.lvl_1_salesrep
            WHEN df.Country in ('ES', 'US') THEN hier.lvl_2_salesrep
        END
            AS AreaManager
        """,
            "hier.lvl_1_salesrep AS lvl_1",
            "hier.lvl_2_salesrep AS lvl_2",
            "hier.lvl_3_salesrep AS lvl_3",
            "hier.lvl_4_salesrep AS lvl_4",
            "hier.lvl_5_salesrep AS lvl_5",
            "hier.lvl_6_salesrep AS lvl_6",
            "hier.lvl_7_salesrep AS lvl_7",
        )
    )
elif datasource == Datasource.NEWSPAGE_PH:
    hier_df = get_hierarchy(df)
    df = (
        df.alias("df")
        .join(hier_df.alias("hier"), on="SalesRepId", how="left")
        .selectExpr(
            "df.*",
            "hier.lvl_2_salesrep AS SalesRep",
            "hier.lvl_1_salesrep AS AreaManager",
            "hier.lvl_1_salesrep AS lvl_1",
            "hier.lvl_2_salesrep AS lvl_2",
            "hier.lvl_3_salesrep AS lvl_3",
            "hier.lvl_4_salesrep AS lvl_4",
            "hier.lvl_5_salesrep AS lvl_5",
            "hier.lvl_6_salesrep AS lvl_6",
            "hier.lvl_7_salesrep AS lvl_7",
        )
    )
elif datasource == Datasource.UNIVERSAL:
    hier_df = get_hierarchy(df)
    df = (
        df.alias("df")
        .join(hier_df.alias("hier"), on="SalesRepId", how="left")
        .selectExpr(
            "df.*",

            """
            CASE
                WHEN df.Country = 'FR' THEN hier.lvl_2_salesrep
                WHEN df.Country = 'RO' THEN hier.lvl_3_salesrep
                WHEN df.Country = 'DE' THEN hier.lvl_4_salesrep
                ELSE hier.lvl_1_salesrep
            END AS SalesRep
            """,

            """
            CASE
                WHEN df.Country = 'FR' THEN hier.lvl_1_salesrep
                WHEN df.Country = 'RO' THEN hier.lvl_2_salesrep
                WHEN df.Country = 'DE' THEN hier.lvl_3_salesrep
                ELSE hier.lvl_1_salesrep
            END AS AreaManager
            """,

            "hier.lvl_1_salesrep AS lvl_1",
            "hier.lvl_2_salesrep AS lvl_2",
            "hier.lvl_3_salesrep AS lvl_3",
            "hier.lvl_4_salesrep AS lvl_4",
            "hier.lvl_5_salesrep AS lvl_5",
            "hier.lvl_6_salesrep AS lvl_6",
            "hier.lvl_7_salesrep AS lvl_7"
        )
    )

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.add_missing_columns(df)
df = target_entity_manager.entity_transformer.apply_defaults(df)

# COMMAND ----------

# DBTITLE 1,Add Audit Columns & Rearrange Columns
df = target_entity_manager.entity_transformer.cast_datatype(df)
df = target_entity_manager.entity_transformer.add_audit_columns(df)
df = target_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

target_entity_manager.entity_writer.write(
    df, mode=write_mode, replace_condition=replace_condition
)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
