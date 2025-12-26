-- Databricks notebook source
CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_silver.mart_country (
  CountryId string,
  CountrySrcId string,
  CountryName string,
  CountryCode string,
  CockpitCode string,
  Source string,
  SourceFile string,
  IsDeleted boolean,
  CreatedDate timestamp,
  LastModifiedDate timestamp,
  ETLDate timestamp,
  CurrencyCode string,
  LegalEntityGroup string,
  ManagementEntity string,
  ManagementEntityCode string,
  MRACode string,
  BusinessAreaCode string,
  BusinessAreaName string,
  BusinessRegionCode string,
  BusinessRegionName string,
  GeographicalRegionCode string,
  GeographicalRegionName string,
  Region string,
  region_id string,
  MedicalCode string
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_silver.mart_partitions (
  partitioncode string,
  PartitionColumn1 string,
  PartitionColumn2 string,
  IsON_PROD_PBI boolean,
  IsON_QA_PBI boolean
) USING DELTA;

-- COMMAND ----------


