-- Databricks notebook source
CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dataQuality_martStats (
  TableName string,
  SourceCountry string,
  Source string,
  Country string,
  RecordCount int,
  PassedRecordCount int,
  BlockedRecordCount int,
  UntestedRecordCount int,
  ETLDate timestamp,
  TestTime timestamp
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dataQuality_goldStats (
  TableName string,
  SourceCountry string,
  Source string,
  Country string,
  PartitionCode string,
  RecordCount int,
  ETLDate timestamp,
  TestTime timestamp
) USING DELTA;

-- COMMAND ----------


