# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.config import Catalog
from pharmacy.utils import create_view, get_view_definition

# COMMAND ----------

# MAGIC %md
# MAGIC ## Constants

# COMMAND ----------

SALES_CATALOG = f"{Catalog.sales_catalog.name}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_customer

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_customer"
view_comment = """
"""
view_definition = f"""
SELECT
  c.CustomerId,
  c.Country,
  c.Source,
  c.CustomerFunctionalType,
  c.IsMasterRecord,
  c.CustomerCode,
  c.CustomerName,
  c.CustomerDescription,
  c.CustomerSearchType,
  c.TradeType,
  c.IntlAcctGrpCode,
  c.IntlBuyGrpCode,
  c.CompanyCode,
  c.GroupCompanyCode,
  a.Name,
  a.AddressLine1,
  a.City,
  a.PostalCode,
  a.Region,
  a.State
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_customer c
    LEFT JOIN (
      SELECT
        *
      FROM
        (
          SELECT
            AccountId,
            Name,
            AddressLine1,
            City,
            PostalCode,
            Region,
            State,
            ROW_NUMBER() OVER (PARTITION BY (AccountId) ORDER BY StartDate desc) AS rownum
          FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_account_2
        ) AS base
      WHERE
        rownum = 1
    ) a
      ON c.CustomerId = a.Accountid
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_execproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_execproduct"
view_comment = """
"""
view_definition = f"""
SELECT
  ExecProductId,
  Country,
  Source,
  Brand,
  ProductDisplayName,
  ProductStatus,
  SubBrand,
  Category,
  CAST(isMasterProduct AS Boolean) AS isMasterProduct,
  Segment,
  'tbd' AS LineOfBusiness,
  'tbd' AS Form,
  'tbd' AS Size,
  Coalesce(ProductRBCode, ExternalId1, ExternalId2) AS GICCode,
  ProductRBCode
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execproduct
WHERE
  ExternalId5 <> 1
  OR ExternalId5 IS NULL
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_execrelatedproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_execrelatedproduct"
view_comment = """
"""
view_definition = f"""
SELECT
  ProductId,
  RelatedProductId,
  ProductRelationshipType,
  IsAutomatedMap,
  IsManualMap,
  IgnoreMap,
  Country,
  Source
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_msl_productgroup

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_msl_productgroup"
view_comment = """
"""
view_definition = f"""
SELECT
  ProductGroupId,
  ProductGroupHashKey,
  StartDate,
  EndDate,
  ProductGroupName,
  ProductGroupTypeCode,
  isManualMap,
  IsAutomatedMap,
  IgnoreMap,
  Country,
  Source,
  FileDate,
  SourceFile
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_productgroup
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_msl_productgroup_additionalattributes

# COMMAND ----------

view = (
    "sales_pharma_cockpit_gold.lov_masterdataapp_msl_productgroup_additionalattributes"
)
view_comment = """
"""
view_definition = f"""
SELECT
  ProductGroupId,
  ProductGroupHashKey,
  explode(AdditionalAttributes) AS (KeyName, ValueName)
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_productgroup
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_msl_productgroupproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_msl_productgroupproduct"
view_comment = """
"""
view_definition = f"""
SELECT
  ProductGroupId,
  ProductGroupHashKey,
  ProductId,
  ProductIdHashKey,
  KeyType,
  StartDate,
  EndDate,
  IsManualMap,
  IsAutomatedMap,
  IgnoreMap,
  Country,
  Source,
  FileDate,
  SourceFile
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_productgroupproduct
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## lov_masterdataapp_relatedcustomer

# COMMAND ----------

view = "sales_pharma_cockpit_gold.lov_masterdataapp_relatedcustomer"
view_comment = """
"""
view_definition = f"""
SELECT
  CustomerId,
  RelatedCustomerId,
  RelationshipType,
  HierarchyName,
  IsManualMap,
  IsAutomatedMap,
  IgnoreMap,
  Country,
  Source
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer
"""

# COMMAND ----------

create_view(view, view_definition, view_comment)
