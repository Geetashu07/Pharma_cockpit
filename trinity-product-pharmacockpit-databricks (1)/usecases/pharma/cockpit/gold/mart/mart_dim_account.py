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
from pharma.env import CatalogManager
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
        source_entity_id = "dim_partnerpos_history"
    case Datasource.NEWSPAGE_HC:
        source_entity_id = "rb01_partnerpos_history"
    case Datasource.CEGEDIM:
        source_entity_id = "dim_customer_history"
    case Datasource.UNIVERSAL:
        source_entity_id = "dim_account_history"
    case Datasource.VEEVA:
        source_entity_id = "account_history"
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
source_df = source_df.filter("is_latest")

logger.info(f"Applying filter expression {country_filter_expression}")
source_df = source_df.filter(country_filter_expression)

if source_df.isEmpty():
    dbutils.notebook.exit("No new records")

mart_region_df = CatalogManager.sales_catalog.get_dataframe(
    "sales_pharma_cockpit_config", "region"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# MAGIC %md
# MAGIC ## Newspage_PH transformations

# COMMAND ----------

# DBTITLE 1,Column renaming
if datasource == Datasource.NEWSPAGE_PH:
    df = source_df.withColumnsRenamed(
        {
            "pos_code": "AccountSrcId",
            "vat_code": "ExternalId1",
            "old_pos_code": "ExternalId4",
            "hq_define1": "ExternalId5",
            "infarmed": "ExternalId14",
            "pos_type": "AccountType_LOV",
            # "plan_to": "SAPPlanTo",
            "key_acc_reg_group": "Classification_LOV",
            "dof": "DegreeOfFreedom_LOV",
            "pos_status": "Status_LOV",
            "pos_desc": "Name",
            "key_acc_desc": "ChainName",
            "address": "AddressLine1",
            "acc_addr1": "AddressLine2",
            "city": "City",
            "postal_code": "PostalCode",
            "state": "State",
            "distributor_channel": "DistributorChannel",
            "longitude": "Longitude",
            "latitude": "Latitude",
            "sales_rep_code": "SalesRepId",
            "sales_rep_name": "SalesRepName",
            "sold_to": "SoldTo",
            "visit_to": "VisitTo",
            "catalogue_attribute": "CatalogueAttribute",
            "coverage": "CoverageMethod",
            "channel": "Channel",
            "ims_landscape": "IMSLandscape",
            "landscape_name": "LandscapeName",
            "mailing": "Mailing",
            "emp_iqvia": "EmpID",
            "sepa": "DebitMandate",
            "wholesale": "Wholesale",
            "sample_track": "SampleTrack",
            "care_service": "CareService",
            "annl_ctrct_prvs_yr": "ContractPY",
            "annl_ctrct_crrt_yr": "ContractTY",
            "goods_purchase": "GoodsPurchase",
            "omnichannel_online_shop": "OnlinePlatform",
            "crdt_limit_exceeded": "CrdtLimitExceeded",
            "trade_type": "TradeType",
            "vs_tgt_pharmacy": "VisionTargetPharmacy",
            "type_of_visit": "VisitFeedback",
            "subclassification": "Subclassification",
            "large_purchasing_coop": "LargePurchasingCoop",
            "small_purchasing_coop": "SmallPurchasingCoop",
            "wholesale_coop": "WholesaleCoop",
            "marketing_coop": "MarketingCoop",
            "regional_coop": "RegionalCoop",
            "apochannel": "Apochannel",
            "advt_showcase": "AdvtShowcase",
            "counter_display": "CounterDisplay",
            "extl_dtl": "ExternalDetailing",
            "extl_dtl_dt": "ExternalDetailingDate",
            "banner": "Banner",
            "contracted_cust": "ContractedCust",
            "buying_group": "BuyingGroup",
            "rb_district": "RBDistrict",
            "rkam_area": "LocalArea",
            "chain": "ChainStoreType",
            "email_address": "EmailAddress",
            "owner_name": "OwnerName",
            "phone_number": "PhoneNumber",
            "fax_number": "FaxNumber",
            "customer_order_email": "CustomerOrderEmail",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )
    df = df.withColumns(
        {
            "Country": F.col("country_code"),
            "StraightThroughMapId": F.concat_ws(
                "_",
                F.lit(datasource.gold_value),
                F.col("country_code"),
                F.col("AccountSrcId"),
            ),
            "ExecAccountSrcId": F.col("AccountSrcId"),
        }
    )

# COMMAND ----------

# DBTITLE 1,Joins for adding attributes
if datasource == Datasource.NEWSPAGE_PH:
    dim_distributor_account_df = CatalogManager.sales_catalog.get_dataframe(
        "sales_pharma_newspage_ph_silver", "dim_distributor_account"
    ).withColumnsRenamed({"country_code": "Country", "pos_code": "AccountSrcId"})

    dim_partnerpos_contact_df = CatalogManager.sales_catalog.get_dataframe(
        "sales_pharma_newspage_ph_silver", "dim_partnerpos_contact"
    ).withColumnsRenamed({"country_code": "Country", "pos_code": "AccountSrcId"})

    contacts_owners_df = (
        dim_partnerpos_contact_df.filter(F.col("is_owner") == True)
        .groupBy("Country", "AccountSrcId")
        .agg(
            F.concat_ws("; ", F.sort_array(F.collect_set("contact_person"))).alias(
                "OwnerName_Contact"
            ),
            F.concat_ws("; ", F.sort_array(F.collect_set("telephone_number"))).alias(
                "PhoneNumber_Contact"
            ),
        )
    )

    distributor_agg_df = (
        dim_distributor_account_df.withColumn(
            "distributor_account_id",
            F.concat_ws(
                "_",
                F.concat_ws(": ", F.col("partner_code"), F.lit(datasource.gold_value)),
                F.col("Country"),
                F.col("account_id"),
            ),
        )
        .withColumn(
            "default_distributor_id",
            F.when(F.col("default_distributor"), F.col("distributor_account_id")),
        )
        .groupBy("Country", "AccountSrcId")
        .agg(
            F.concat_ws(" | ", F.collect_list("distributor_account_id")).alias(
                "DistributorAccounts"
            ),
            F.concat_ws(" | ", F.collect_list("default_distributor_id")).alias(
                "DefaultDistributors"
            ),
        )
        .withColumn(
            "DefaultDistributors",
            F.when(F.col("DefaultDistributors") == "", None).otherwise(
                F.col("DefaultDistributors")
            ),
        )
    )

    df = (
        df.join(contacts_owners_df, on=["Country", "AccountSrcId"], how="left")
        .join(distributor_agg_df, on=["Country", "AccountSrcId"], how="left")
    ).withColumns(
        {
            "OwnerName": F.coalesce(F.col("OwnerName_Contact"), F.col("OwnerName")),
            "PhoneNumber": F.coalesce(F.col("PhoneNumber_Contact"), F.col("PhoneNumber")),
        }
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Newspage_HC Transformations

# COMMAND ----------

if datasource == Datasource.NEWSPAGE_HC:
    df = source_df.filter(F.col("is_latest")).withColumnsRenamed(
        {
            "pos_code": "ExecAccountSrcId",
            "pos_desc": "Name",
            "key_acc_reg_group": "Classification_LOV",
            "pos_type": "AccountType_LOV",
            "pos_status": "Status_LOV",
            "business_name": "ChainName",
            "address": "AddressLine1",
            "city": "City",
            "postal_code": "PostalCode",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )
    df = df.withColumns(
        {
            "Country": F.col("country_code"),
            "State": F.lit(None).cast("string"),
            "CoverageMethod": F.lit('Rep'),
            "ExternalId2": F.lit(None).cast("string"),
            "SoldTo": F.lit(None).cast("string"),
            "DegreeOfFreedom_LOV": F.lit(None).cast("string"),
        }
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cegedim Transformations

# COMMAND ----------

if datasource == Datasource.CEGEDIM:
    ...

# COMMAND ----------

# MAGIC %md
# MAGIC ## Universal Transformations

# COMMAND ----------

if datasource == Datasource.UNIVERSAL:
    ...

# COMMAND ----------

# MAGIC %md
# MAGIC ## Veeva Transformations

# COMMAND ----------

if datasource == Datasource.VEEVA:
    df = source_df.filter(F.col("is_latest"))
    df = df.withColumnsRenamed(
        {
            "id": "ExecAccountSrcId",
            "country_code": "Country",
            "external_id": "ExternalId1",
            "account_identifier": "ExternalId2",
            "name": "Name",
            "segmentation": "Classification_LOV",
            "account_type": "AccountType_LOV",
            "account_status": "Status_LOV",
            "plan_to_account_sap_id": "SAPPlanTo",
            "primary_address_qs": "AddressLine1",
            "primary_city_qs": "City",
            "primary_zip_postal_code": "PostalCode",
            "primary_state": "State",
            "start_date": "StartDate",
            "end_date": "EndDate",
        }
    )
    df = df.withColumns({
            "DegreeOfFreedom_LOV": F.lit(None).cast("string"),
            "SoldTo": F.when(F.length(F.col("ExternalId1")) == 12, F.col("ExternalId1")).otherwise(F.lit("None"))
        }
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Common Transformations

# COMMAND ----------

final_df = df.withColumn("Source", F.lit(datasource.gold_value))

# COMMAND ----------

mart_region_df = (
    mart_region_df.withColumnsRenamed({"country": "Country", "postal_code": "PostalCode"}).select("Country", "PostalCode", "region")
    .distinct()
    .withColumn(
        "rn",
        F.row_number().over(
            W.partitionBy("Country", "PostalCode").orderBy("PostalCode")
        ),
    )
    .filter(F.col("rn") == 1)
    .select("PostalCode", "Country", "region")
)

final_df = (
    final_df.join(mart_region_df, on=["Country", "PostalCode"], how="left")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Apply LOV Mappings

# COMMAND ----------

final_df = target_entity_manager.entity_transformer.apply_lov_mappings(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Generic config based Transformations

# COMMAND ----------

final_df = target_entity_manager.entity_transformer.add_partition_code(final_df)
final_df = target_entity_manager.entity_transformer.rename_columns(final_df)
final_df = target_entity_manager.entity_transformer.derive_columns(final_df)
final_df = target_entity_manager.entity_transformer.add_missing_columns(final_df)
final_df = target_entity_manager.entity_transformer.apply_defaults(final_df)
final_df = target_entity_manager.entity_transformer.cast_datatype(final_df)

# COMMAND ----------

if datasource == Datasource.VEEVA:
    final_df = final_df.withColumn("AccountId", F.coalesce(F.col("mapped_account_id"), F.col("AccountId")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Add Audit Columns & Rearrange Columns

# COMMAND ----------

final_df = target_entity_manager.entity_transformer.add_partition_code(final_df)
final_df = target_entity_manager.entity_transformer.add_audit_columns(final_df)
final_df = target_entity_manager.entity_transformer.select_columns(final_df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

target_entity_manager.entity_writer.write(
    final_df, mode=write_mode, replace_condition=replace_condition
)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
