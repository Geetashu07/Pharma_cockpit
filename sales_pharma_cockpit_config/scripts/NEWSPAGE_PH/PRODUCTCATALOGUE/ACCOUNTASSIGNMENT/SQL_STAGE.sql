CREATE OR REPLACE TEMPORARY VIEW stage_product_catalogue_accountassignment AS
SELECT
  concat_ws('_', Source, CompanyCode, ProductCatalogueCode) AS ProductCatalogueId,
  ProductCatalogueCode AS ProductCatalogueSrcId,
  concat_ws('_', Source, CompanyCode, POSCode) AS ExecAccountId,
  POSCode AS ExecAccountSrcId,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  dedup_RB01_PRDCATA_CUST_ASSIGNMENT;