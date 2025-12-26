CREATE OR REPLACE TEMPORARY VIEW stage_product_catalogue AS
SELECT
  concat_ws('_', Source, CompanyCode, ProductCatalogueCode) AS ProductCatalogueId,
  ProductCatalogueCode AS ProductCatalogueSrcId,
  ProductCatalogueDesc AS ProductCatalogueDescription,
  StartDate,
  EndDate,
  if(ImportedFromSAP = 'Y', 1, 0) AS ImportedFromSAP,
  CASE
    WHEN NewCustomerFlag = '1' THEN 1
    WHEN NewCustomerFlag = '0' THEN 0
  END AS NewCustomerFlag,
  ShortDesc,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  (
    SELECT
      CompanyCode,
      ProductCatalogueCode,
      ProductCatalogueDesc,
      StartDate,
      EndDate,
      ImportedFromSAP,
      NewCustomerFlag,
      ShortDesc,
      Source,
      source_filename,
      row_number() OVER (
          PARTITION BY CompanyCode, ProductCatalogueCode
          ORDER BY date_id DESC, date_id_time DESC
        ) AS rn
    FROM
      dedup_RB01_PRDCATA_PRD_ASSIGNMENT
  )
WHERE
  rn = 1;