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

def get_salesrepterritory_hierarchy(df):
    # -----------------------------------------
    # 1. Territory Hierarchy (cte_territory_hierarchy)
    # -----------------------------------------
    levels = [df.alias(f"lvl_{i}") for i in range(1, 9)]

    join_conds = [
        (
            (levels[i - 1]["SalesTerritorySrcId"] == levels[i]["ParentTerritorySrcId"])
            & (levels[i - 1]["Country"] == levels[i]["Country"])
        )
        for i in range(1, 8)
    ]

    # is_latest filter same as SQL
    filter_cond = (levels[0]["is_latest"]) & (
        levels[0]["ParentTerritorySrcId"].isNull()
    )
    for i in range(1, 8):
        filter_cond &= (levels[i]["is_latest"]) | (levels[i]["is_latest"].isNull())

    territory_hier_df = levels[0]
    for i in range(1, 8):
        territory_hier_df = territory_hier_df.join(levels[i], join_conds[i - 1], "left")

    territory_hier_df = territory_hier_df.filter(filter_cond).selectExpr(
        *[
            f"lvl_{i}.SalesTerritoryId as lvl{i}id_salesterritoryid"
            for i in range(1, 9)
        ],
        *[f"lvl_{i}.TerritoryName as lvl_{i}_territory" for i in range(1, 9)],
        "lvl_1.Source as Source",
        "lvl_1.Country as Country",
    )

    # -----------------------------------------
    # 2. SalesRep Hierarchy (cte_salesrep_hierarchy)
    # -----------------------------------------
    ut_levels = [userterritory_df.alias(f"ut_lvl_{i}") for i in range(1, 9)]
    sr_levels = [salesrep_df.alias(f"sr_lvl_{i}") for i in range(1, 9)]
    cte = territory_hier_df.alias("cte")

    salesrep_hier_df = cte
    for i in range(1, 9):
        # userterritory join
        salesrep_hier_df = salesrep_hier_df.join(
            ut_levels[i - 1],
            (cte[f"lvl{i}id_salesterritoryid"] == ut_levels[i - 1]["SalesTerritoryId"])
            & (
                (
                    ut_levels[i - 1]["EndDate"]
                    >= F.date_format(F.current_date(), "yyyy-MM-dd")
                )
                | ut_levels[i - 1]["EndDate"].isNull()
            ),
            "left",
        )

        # salesrep join
        sr_join_cond = (
            ut_levels[i - 1]["SalesRepId"] == sr_levels[i - 1]["SalesRepId"]
        ) & ((sr_levels[i - 1]["is_latest"]) | sr_levels[i - 1]["is_latest"].isNull())

        # ManagerId NULL only for level 1 (SQL logic)
        if i == 1:
            sr_join_cond &= sr_levels[i - 1]["ManagerId"].isNull()

        salesrep_hier_df = salesrep_hier_df.join(
            sr_levels[i - 1],
            sr_join_cond,
            "left",
        )

    salesrep_hier_df = salesrep_hier_df.filter(
        F.col("cte.Source").isin("Cegedim 46 File", "Newspage_PH", "Universal")
    )

    # select matching SQL
    salesrep_hier_df = salesrep_hier_df.selectExpr(
        *[f"lvl{i}id_salesterritoryid" for i in range(1, 9)],
        *[f"lvl_{i}_territory" for i in range(1, 9)],
        *[f"sr_lvl_{i}.SalesRepId as lvl_{i}_salesrepid" for i in range(1, 9)],
        *[f"sr_lvl_{i}.DisplayName as lvl_{i}_salesrep" for i in range(1, 9)],
        "cte.Source as Source",
        "cte.Country as Country",
    )

    # -----------------------------------------
    # 3. Territory-level UNIONs (cte_lvlX_salesterritory)
    # -----------------------------------------
    union_dfs = []
    for i in range(1, 9):
        select_exprs = [
            F.col(f"lvl{i}id_salesterritoryid").alias("salesterritoryid"),
            F.col(f"lvl_{i}_salesrepid").alias("salesrepid"),
        ]

        # fill level territories exactly like SQL
        for j in range(1, 9):
            if j <= i:
                select_exprs.append(F.col(f"lvl_{j}_territory"))
            else:
                select_exprs.append(F.lit(None).alias(f"lvl_{j}_territory"))

        select_exprs.append(F.col("Country"))
        select_exprs.append(F.col("Source"))

        df_level = (
            salesrep_hier_df.filter(F.col(f"lvl{i}id_salesterritoryid").isNotNull())
            .select(*select_exprs)
            .distinct()
        )
        union_dfs.append(df_level)

    final_territory_df = union_dfs[0]
    for df_next in union_dfs[1:]:
        final_territory_df = final_territory_df.unionByName(
            df_next, allowMissingColumns=True
        )

    # -----------------------------------------
    # 4. FULL OUTER JOIN SalesRep Unification (cte_alllevel_salesrep)
    # -----------------------------------------
    # replicate SQL full outer join via union + groupBy

    rep_cols = {f"lvl_{i}_salesrep" for i in range(1, 9)}

    sr_union = None
    for i in range(1, 9):
        df_i = salesrep_hier_df.select(
            F.col(f"lvl_{i}_salesrepid").alias("salesrepid"),
            *[F.col(f"lvl_{j}_salesrep") for j in range(1, 9)],
            "Country",
            "Source",
        ).filter(F.col("salesrepid").isNotNull())

        sr_union = df_i if sr_union is None else sr_union.unionByName(df_i, True)

    cte_all_salesrep_df = sr_union.groupBy("salesrepid", "Country", "Source").agg(
        *[
            F.max(F.col(f"lvl_{i}_salesrep")).alias(f"lvl_{i}_salesrep")
            for i in range(1, 9)
        ]
    )

    # -----------------------------------------
    # 5. Join with partition table (SQL logic)
    # -----------------------------------------
    final_df = (
        final_territory_df.alias("t1")
        .join(
            cte_all_salesrep_df.alias("sr"),
            ["salesrepid", "Country", "Source"],
            "left",
        )
        .select(
            "t1.salesterritoryid",
            "t1.salesrepid",
            *[f"t1.lvl_{i}_territory" for i in range(1, 9)],
            *[f"sr.lvl_{i}_salesrep" for i in range(1, 9)],
            "t1.Country",
            "t1.Source",
        )
    )

    return final_df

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
        source_entity_id = "dim_geotree_history"
        salesrep_entity_id = "dim_salesman_history"
        userterritory_entity_id = "dim_slsman_trty_history"
    case Datasource.NEWSPAGE_HC:
        source_entity_id = "rb02_geotree_history"
        salesrep_entity_id = "rb01_salesman_history"
        userterritory_entity_id = "rb01_partnerpos_history"
    case Datasource.CEGEDIM:
        source_entity_id = ""
    case Datasource.UNIVERSAL:
        source_entity_id = "dim_sales_territory_history"
        salesrep_entity_id = "dim_sales_rep_history"
        userterritory_entity_id = "dim_user_territory_history"

    case Datasource.VEEVA:
        source_entity_id = "sales_territory_history"
        userterritory_entity_id = "user_territory_history"
        salesrep_entity_id = "sales_rep_history"
    case _:
        dbutils.notebook.exit(f"Cannot build entity for {datasource.name} as there is no corresponding entity in silver layer")

source_entity_manager = EntityManager(
    lakehouse_id=datasource,
    entity_id=source_entity_id,
    layer_id=Layer.SILVER,
)
salesrep_entity_manager = EntityManager(
    lakehouse_id=datasource,
    entity_id=salesrep_entity_id,
    layer_id=Layer.SILVER,
)
mart_dim_salesrep_entity_manager = EntityManager(
    lakehouse_id=Usecase.COCKPIT,
    entity_id="mart_dim_salesrep",
    layer_id=Layer.GOLD,
)
userterritory_entity_manager = EntityManager(
    lakehouse_id=datasource,
    entity_id=userterritory_entity_id,
    layer_id=Layer.SILVER,
)

source_df = source_entity_manager.entity_reader.read()
source_df = source_df.filter("is_latest")

salesrep_source_df = salesrep_entity_manager.entity_reader.read()
salesrep_source_df = salesrep_source_df.filter("is_latest")
salesrep_source_df = salesrep_source_df.filter(country_filter_expression)

userterritory_source_df = userterritory_entity_manager.entity_reader.read()
userterritory_source_df = userterritory_source_df.filter("is_latest")
userterritory_source_df = userterritory_source_df.filter(country_filter_expression)

mart_dim_salesrep_df = mart_dim_salesrep_entity_manager.entity_reader.read()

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
    df = source_df.withColumnsRenamed(
        {
            "node_id": "SalesTerritorySrcId",
            "node_desc": "TerritoryName",
            "p_node_id": "ParentTerritorySrcId",
            "level_no": "GeotreeLevel",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "country_code": "Country",
        }
    )
    df = df.withColumns(
        {
            "IsParent": F.when(F.col("ParentTerritorySrcId").isNull(), 0).otherwise(1),
        }
    )

    salesrep_df = salesrep_source_df.withColumnsRenamed(
        {
            "sales_rep_code": "SalesRepSrcId",
            "sales_rep_name": "DisplayName",
            "manager_code": "ManagerSrcId",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "country_code": "Country",
        }
    )
    salesrep_df = salesrep_df.withColumns(
        {
            "ManagerId": F.concat_ws(
                "_", F.lit("Newspage_PH"), F.col("Country"), F.col("ManagerSrcId")
            ),
        }
    )

    userterritory_df = userterritory_source_df.withColumnsRenamed(
        {
            "node_id": "SalesTerritorySrcId",
            "sales_rep_code": "SalesRepSrcId",
            "position_code": "PositionCode",
            "position_description": "PositionDescription",
            "position_type": "PositionType",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "country_code": "Country",
        }
    )
    userterritory_df = userterritory_df.withColumn(
        "UserTerritorySrcId",
        F.concat_ws("_", F.col("SalesRepSrcId"), F.col("SalesTerritorySrcId")),
    )

# COMMAND ----------

# DBTITLE 1,Newspage_HC transformations
if datasource == Datasource.NEWSPAGE_HC:
    tree = source_df.alias("tree")  
    store_src = userterritory_source_df.alias("store_src") 
    rep_src = salesrep_source_df.alias("rep_src")  

    store = store_src.groupBy(
        F.col("country_code").alias("CompanyCode"), "partner_code", "pos_code"
    ).agg(
        F.first("pos_desc").alias("POSDesc"),
        F.first("sales_rep_code").alias("SalesRepCode"),
    )
    rep = rep_src.select(
        F.col("country_code").alias("CompanyCode"), "sales_rep_code"
    ).dropDuplicates()
    rep_to_terr = (
        tree.join(store, tree.pos_code == store.pos_code)
        .join(rep, store.SalesRepCode == rep.sales_rep_code)
        .select(
            tree.country_code.alias("Country"),
            F.lit("Newspage_HC").alias("Source"),
            F.concat(
                F.lit("Newspage_HC_"),
                rep.CompanyCode,
                F.lit("_"),
                tree.node_id,
                F.lit("_"),
                rep.sales_rep_code,
            ).alias("UserTerritoryId"),
            F.concat(tree.node_id, F.lit("_"), rep.sales_rep_code).alias(
                "UserTerritorySrcId"
            ),
            F.concat(
                F.lit("Newspage_HC_"), rep.CompanyCode, F.lit("_"), rep.sales_rep_code
            ).alias("SalesRepId"),
            rep.sales_rep_code.alias("SalesRepSrcId"),
            F.concat(
                F.lit("Newspage_HC_"), tree.country_code, F.lit("_"), tree.node_id
            ).alias("SalesTerritoryId"),
            tree.node_id.alias("SalesTerritorySrcId"),
            F.lit(1).alias("IsActive"),
            tree.start_date.alias("StartDate"),
            tree.end_date.alias("EndDate"),
            tree.date_id.alias("LastModifiedDate"),
            F.lit(None).alias("LastModifiedById"),
            F.lit(None).alias("SystemModstamp"),
            F.current_timestamp().alias("ETLDate"),
            tree.date_id,
        )
    )

    userterritory_df = (
        rep_to_terr.where(F.col("Country") == "MX")
        .groupBy(
            "Country",
            "Source",
            "UserTerritoryId",
            "SalesRepId",
            "SalesTerritoryId",
            "date_id",
        )
        .agg(
            F.first("UserTerritorySrcId").alias("UserTerritorySrcId"),
            F.first("SalesRepSrcId").alias("SalesRepSrcId"),
            F.first("SalesTerritorySrcId").alias("SalesTerritorySrcId"),
            F.first("IsActive").alias("IsActive"),
            F.first("StartDate").alias("StartDate"),
            F.first("EndDate").alias("EndDate"),
            F.first("LastModifiedDate").alias("LastModifiedDate"),
            F.first("LastModifiedById").alias("LastModifiedById"),
            F.first("SystemModstamp").alias("SystemModstamp"),
            F.first("ETLDate").alias("ETLDate"),
        )
    )
    userterritory_df = userterritory_df.select(
        "UserTerritorySrcId", "SalesTerritorySrcId", "SalesRepSrcId", "StartDate", "EndDate", "Country"
    )

    userterritory_df = userterritory_df.withColumns(
        {
            "PositionCode": F.lit(None),
            "PositionDescription": F.lit(None),
            "PositionType": F.lit(None),
        }
    )

    df = source_df.withColumnsRenamed(
        {
            "node_id": "SalesTerritorySrcId",
            "node_desc": "TerritoryName",
            "pnode_id": "ParentTerritorySrcId",
            "start_date": "StartDate",
            "end_date": "EndDate",
            "country_code": "Country",
        }
    )
    df = df.withColumns(
        {
            "IsParent": F.when(F.col("ParentTerritorySrcId").isNull(), 0).otherwise(1),
        }
    )

    salesrep_df = salesrep_source_df.withColumnsRenamed(
        {
            "sales_rep_code": "SalesRepSrcId",
            "country_code": "Country",
            "sales_rep_name": "Username",
        }
    )
    salesrep_df = salesrep_df.withColumns(
        {
            "DisplayName": F.col("Username"),
        }
    )

# COMMAND ----------

# DBTITLE 1,Cegedim Transformations
if datasource == Datasource.CEGEDIM:
    df = source_df.withColumnsRenamed()

# COMMAND ----------

# DBTITLE 1,Universal Transformations
if datasource == Datasource.UNIVERSAL:
    df = source_df.withColumnsRenamed(
        {
            "sales_territory_id": "SalesTerritoryId",
            "sales_territory_src_id": "SalesTerritorySrcId",
            "territory_name": "TerritoryName",
            "description": "Description",
            "country_code": "Country",
            "source": "Source",
            "parent_territory_id": "ParentTerritorySrcId",
        }     
    )
    salesrep_df = salesrep_source_df.withColumnsRenamed(
        {
            "sales_rep_src_id": "SalesRepSrcId",
            "sales_team_name": "SalesTeamName",
            "user_name": "UserName",
            "display_name": "DisplayName",
            "area_manager": "AreaManager",
            "country_code": "Country",
            "manager_src_id": "ManagerSrcId",
        }
    )
    salesrep_df = salesrep_df.withColumns(
        {
            "ManagerId": F.concat_ws(
                "_", F.lit("Universal"), F.col("Country"), F.col("ManagerSrcId")
            ),
        }
    )
    userterritory_df = userterritory_source_df.withColumnsRenamed(
        {
            "user_territory_src_id": "UserTerritorySrcId",
            "sales_rep_src_id": "SalesRepSrcId",
            "sales_territory_src_id": "SalesTerritorySrcId",
            "country_code": "Country",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )
    userterritory_df = userterritory_df.withColumns(
        {
            "PositionCode":        F.lit(None).cast("string"),
            "PositionDescription": F.lit(None).cast("string"),
            "PositionType":        F.lit(None).cast("string"),
        }
    )
    df = df.withColumn("lvl_1_territory", F.col("TerritoryName"))

    

# COMMAND ----------

# DBTITLE 1,Veeva Transformations
if datasource == Datasource.VEEVA:
    df = source_df.filter(
        (F.col("is_latest"))
        & (
            (F.col("country_code") != "ES")
            | (
                (F.col("country_code") == "ES")
                & (F.col("description").like("%ES-HC-FARMACIA %"))
            )
        )
    ).withColumnsRenamed(
        {
            "id": "SalesTerritorySrcId",
            "parent_territory_id": "ParentTerritorySrcId",
            "name": "TerritoryName",
            "description": "Description",
            "country_code": "Country",
        }
    )

    userterritory_df = userterritory_source_df.withColumnsRenamed(
        {   
            "id": "UserTerritorySrcId",
            "territory_id": "SalesTerritorySrcId",
            "country_code": "Country",
            "user_id": "SalesRepSrcId",
            "is_latest": "is_latest",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )

    userterritory_df = userterritory_df.withColumns(
        {
            "PositionCode": F.lit(None),
            "PositionDescription": F.lit(None),
            "PositionType": F.lit(None),
        }
    )

    salesrep_df = salesrep_source_df.filter(F.col("is_latest")).withColumnsRenamed(
        {
            "id": "SalesRepSrcId",
            "manager_id": "ManagerSrcId",
            "country_code": "Country",
            "name": "DisplayName",
            "is_latest": "is_latest",
        }
    )

# COMMAND ----------

# DBTITLE 1,Common Transformations
dataframes = [df, userterritory_df, salesrep_df]
df_names = ["df", "userterritory_df", "salesrep_df"]

for i, d in enumerate(dataframes):
    dataframes[i] = d.withColumn("Source", F.lit(datasource.gold_value))

df, userterritory_df, salesrep_df = dataframes

# COMMAND ----------

# DBTITLE 1,Some temporary Id transformations
userterritory_df = userterritory_df.withColumns(
    {
        "UserTerritoryId": F.concat_ws(
            "_", F.col("Source"), F.col("Country"), F.col("UserTerritorySrcId")
        ),
        "SalesTerritoryId": F.concat_ws(
            "_",
            F.col("Source"),
            F.col("Country"),
            F.col("SalesTerritorySrcId"),
        ),
        "SalesRepId": F.concat_ws(
            "_", F.col("Source"), F.col("Country"), F.col("SalesRepSrcId")
        ),
    }
)

salesrep_df = salesrep_df.withColumns(
    {
        "SalesRepId": F.concat_ws(
            "_", F.col("Source"), F.col("Country"), F.col("SalesRepSrcId")
        ),
    }
)
salesrep_df = salesrep_df.join(
    mart_dim_salesrep_df, on="SalesRepId", how="left"
).select(salesrep_df["*"], mart_dim_salesrep_df["SalesRepProfile"])

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.rename_columns(df)
df = target_entity_manager.entity_transformer.add_partition_code(df)
df = target_entity_manager.entity_transformer.derive_columns(df)

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

df = df.alias("df")
ut = userterritory_df.alias("ut")
sr = salesrep_df.alias("sr")

df = (
    df.join(
        ut,
        on=F.concat_ws("_", df["Source"], df["Country"], df["SalesTerritorySrcId"])
        == ut["SalesTerritoryId"],
        how="left",
    )
    .join(
        sr,
        on=ut["SalesRepId"] == sr["SalesRepId"],
        how="left",
    )
    .select(
        df["*"],
        ut["PositionCode"],
        ut["PositionDescription"],
        ut["PositionType"],
        ut["StartDate"].alias("ut_StartDate"),
        ut["EndDate"].alias("ut_EndDate"),
        F.concat(
            F.lit("["),
            F.coalesce(df["TerritoryName"], F.lit("")),
            F.lit("] "),
            F.coalesce(sr["DisplayName"], F.lit("")),
        ).alias("LatestSalesRep"),
        F.coalesce(sr["DisplayName"], F.lit("")).alias("LatestSalesRepWithoutTN"),
        sr["SalesRepProfile"],
    )
    .distinct()
)

if datasource in [Datasource.NEWSPAGE_PH, Datasource.UNIVERSAL]:
    salesrepterritory_hierarchy_df = get_salesrepterritory_hierarchy(df)
    df = df.alias("df")
    srth = salesrepterritory_hierarchy_df.alias("srth")

    df = (
        df.join(
            srth,
            on=F.concat_ws("_", df["Source"], df["Country"], df["SalesTerritorySrcId"])
            == srth["SalesTerritoryId"],
            how="left",
        )
        .select(
            df["*"],
            srth["lvl_1_territory"],
            srth["lvl_2_territory"],
            srth["lvl_3_territory"],
            srth["lvl_4_territory"],
            srth["lvl_5_territory"],
            srth["lvl_6_territory"],
            srth["lvl_7_territory"],
            srth["lvl_8_territory"],
        )
        .distinct()
    )

df = (
    df.select(
        "*",
        F.row_number()
        .over(
            W.partitionBy(
                F.concat_ws("_", df["Source"], df["Country"], df["SalesTerritorySrcId"])
            ).orderBy(
                [
                    F.when(
                        (F.col("SalesRepProfile") == "Sales Rep") | F.col("SalesRepProfile").isNull(),
                        0,
                    ).otherwise(1),
                    F.col("ut_EndDate").desc(),
                    F.col("ut_StartDate").desc(),
                ]
            )
        )
        .alias("dups_rank"),
    )
    .where("dups_rank = 1")
    .drop("dups_rank")
)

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
