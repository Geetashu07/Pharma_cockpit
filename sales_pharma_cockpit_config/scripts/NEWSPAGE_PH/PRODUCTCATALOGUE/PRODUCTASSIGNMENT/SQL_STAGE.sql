CREATE OR REPLACE TEMPORARY VIEW stage_product_catalogue_productassignment AS
SELECT
  concat_ws('_', Source, CompanyCode, ProductCatalogueCode) AS ProductCatalogueId,
  ProductCatalogueCode AS ProductCatalogueSrcId,
  concat_ws('_', Source, CompanyCode, ProductCode) AS ExecProductId,
  ProductCode AS ExecProductSrcId,
  MinDiscPerc,
  MaxDiscPerc,
  MinFoc,
  MaxFoc,
  MaxRepDiscPerc,
  MinOrderQuantity,
  MaxOrderQuantity,
  if(ExcludeMinOrderValue = 'Y', 1, 0) AS ExcludeMinOrderValue,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  dedup_RB01_PRDCATA_PRD_ASSIGNMENT;