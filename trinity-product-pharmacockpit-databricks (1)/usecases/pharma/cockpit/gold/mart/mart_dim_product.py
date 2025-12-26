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
        source_entity_id = "dim_product"
    case Datasource.NEWSPAGE_HC:
        source_entity_id = "rb01_product"
    case Datasource.CEGEDIM:
        source_entity_id = ""
    case Datasource.UNIVERSAL:
        source_entity_id = "dim_product"
    case Datasource.VEEVA:
        source_entity_id = "product"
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
    df = source_df.join(
        source_df.select(
            "country_code",
            F.col("product_code").alias("parent_product_code"),
            F.col("product_desc").alias("parent_product_desc"),
        ),
        on=["country_code", "parent_product_code"],
        how="left",
    )

    df = (
        df.withColumn("ProductRBCode", F.col("product_code"))
        .withColumn("ProductDesc", F.col("product_desc"))
        .withColumn(
            "ExternalId5",
            F.when(F.col("product_type_code") == "C", F.lit(1)).otherwise(F.lit(0)),
        )
        .withColumn(
            "ProductDisplayName",
            F.concat(
                F.coalesce(F.col("product_desc"), F.col("product_code")),
                F.lit(" ("),
                F.col("product_code"),
                F.lit(")"),
            ),
        )
        .withColumn(
            "BrandCode",
            F.array_join(
                F.array_distinct(
                    F.split(
                        F.regexp_replace(
                            F.col("brand_hier_level1_code"), r"(^,|,$)", ""
                        ),
                        ",",
                    )
                ),
                ",",
            ),
        )
        .withColumn(
            "SegmentCode",
            F.array_join(
                F.array_distinct(
                    F.split(
                        F.regexp_replace(
                            F.col("brand_hier_level2_code"), r"(^,|,$)", ""
                        ),
                        ",",
                    )
                ),
                ",",
            ),
        )
        .withColumn(
            "ParentProductDescription",
            F.when(
                F.col("parent_product_desc").isNotNull(),
                F.concat(
                    F.col("parent_product_desc"),
                    F.lit(" ("),
                    F.col("parent_product_code"),
                    F.lit(")"),
                ),
            ),
        )
    )

    df = df.withColumnsRenamed(
        {
            "product_code": "ExecProductSrcId",
            "country_code": "Country",
            "national_cd": "ExternalId1",
            "eanupc_code": "EANCode",
            "cat_group": "ProductTypeCode_LOV",
            "uom_code": "UnitOfMeasure",
            "product_status": "ProductStatus_LOV",
            "brand_hier_level3_code": "ProductGroup",
            "brand_hier_level1_desc": "Brand_LOV",
            "product_desc": "SubBrand_LOV",
            "hand_held_desc": "HandHeldDesc",
            "brand_hier_level2_desc": "Segment",
            "parent_product_code": "ParentProductCode",
        }
    )

# COMMAND ----------

# DBTITLE 1,Newspage_HC transformations
if datasource == Datasource.NEWSPAGE_HC:
    df = source_df.withColumn(
        "ProductDisplayName",
        F.coalesce(F.col("product_desc"), F.col("product_code")),
    )

    df = df.withColumnsRenamed(
        {
            "product_code": "ExecProductSrcId",
            "country_code": "Country",
            "brand_hier_level4_desc": "Brand_LOV",
            "product_desc": "SubBrand_LOV",
            "product_status": "ProductStatus_LOV",
            "eanupc_code": "EANCode",
        }
    )
    df = df.withColumns(
        {
            "BrandCode": F.lit(None).cast("string"),
            "ProductTypeCode_LOV": F.lit(None).cast("string"),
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
            "exec_product_src_id": "ExecProductSrcId",
            "external_id_2": "ExternalId2",
            "country_code": "Country",
            "product_display_name": "ProductDisplayName",
            "product_rb_code": "ProductRBCode",
            "unit_of_measure": "UnitOfMeasure",
            "brand": "Brand_LOV",
            "subbrand": "SubBrand_LOV",
            "product_status": "ProductStatus_LOV",
            "product_type_code": "ProductTypeCode_LOV",
            "product_group": "ProductGroup",
            "ean_code": "EANCode",
        }
    )

# COMMAND ----------

# DBTITLE 1,Veeva Transformations
if datasource == Datasource.VEEVA:
    df = source_df.withColumnsRenamed(
        {
            "id": "ExecProductSrcId",
            "external_id2": "ExternalId2",
            "country_code": "Country",
            "is_deleted": "IsDeleted",
            "description": "CycleDescription",
            "name": "ProductDisplayName",
            "power_brand": "Brand_LOV",
            "brand": "SubBrand_LOV",
        }
    )

# COMMAND ----------

# DBTITLE 1,Common Transformations
df = df.withColumn("Source", F.lit(datasource.gold_value))

# COMMAND ----------

# DBTITLE 1,Generic config based Transformations
df = target_entity_manager.entity_transformer.rename_columns(df)
df = target_entity_manager.entity_transformer.add_partition_code(df)
df = target_entity_manager.entity_transformer.derive_columns(df)
df = target_entity_manager.entity_transformer.add_missing_columns(df)
df = target_entity_manager.entity_transformer.apply_defaults(df)

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

# DBTITLE 1,Apply LOV Mappings
df = df.withColumns(
    {
        "isSecondaryDisplay_LOV": F.col("SubBrand"),
        "isPrimaryDisplay_LOV": F.col("SubBrand"),
        "isSecondaryDisplay": F.lit(None),
        "isPrimaryDisplay": F.lit(None),
    }
)
df = target_entity_manager.entity_transformer.apply_lov_mappings(df)

# COMMAND ----------

# DBTITLE 1,coalesce after lov mapping
df = df.withColumns(
    {
        "Brand_LOV": F.coalesce(F.col("Brand_LOV"), F.col("SubBrand")),
        "SubBrand_LOV": F.coalesce(F.col("SubBrand_LOV"), F.col("ProductDisplayName")),
        "isDisplay": F.when(
            ((F.col("isPrimaryDisplay") == "1") | (F.col("isSecondaryDisplay") == "1")),
            F.lit(1),
        ).otherwise(F.lit(0)),
        "isSample": F.when(
            (F.col("ProductTypeCode") == "Sample") | (F.col("SubBrand") == "Samples"),
            F.lit(1),
        ).otherwise(F.lit(0)),
    }
)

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
