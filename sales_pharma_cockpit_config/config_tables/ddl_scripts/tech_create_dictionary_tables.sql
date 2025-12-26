-- Databricks notebook source
CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_column 
(
  ColumnId string,
  TableId string,
  SchemaName string,
  TableName string,
  ColumnName string,
  Description string,
  IsPartition boolean,
  OrdinalPosition int,
  DataType string,
  IsDeleted boolean
) USING DELTA

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_column_dataprofile (
  ColumnId string,
  Country string,
  ColumnName string,
  PctNotNull bigint
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_nested_group_config (
  Group string,
  ParentGroups array<string>
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_regional_access_permissions (
  UserName string,
  UserId string,
  GroupId string,
  GroupName string
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_regional_access_permissions_grouped (
  UserName array<string>,
  GroupName array<string>
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_table (
  TableId string,
  SchemaName string,
  TableName string,
  Description string,
  Location string,
  CreateStatement string,
  IsView boolean,
  TableFormat string,
  IsPartitioned boolean,
  PartitionColumns string,
  NumFiles int,
  SizeInBytes double,
  IsDeleted boolean
) USING DELTA;

-- COMMAND ----------

CREATE TABLE trinity_dev_domain_sales.sales_pharma_cockpit_config.dictionary_table_dataprofile (
  TableId string,
  Country string,
  NumRecords bigint
) USING DELTA;

-- COMMAND ----------


