CREATE OR REPLACE TEMPORARY VIEW stage_product_catalogue_salesrepassignment AS
SELECT
  concat_ws('_', Source, CompanyCode, ProductCatalogueCode) AS ProductCatalogueId,
  ProductCatalogueCode AS ProductCatalogueSrcId,
  concat_ws('_', Source, CompanyCode, SalesRepCode) AS SalesRepId,
  SalesRepCode AS SalesRepSrcId,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  dedup_RB01_PRDCATA_SALESMAN_ASSIGNMENT;