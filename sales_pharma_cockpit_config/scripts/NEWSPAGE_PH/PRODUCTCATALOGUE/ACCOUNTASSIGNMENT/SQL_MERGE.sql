MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productcatalogue_accountassignment as TRG USING stage_product_catalogue_accountassignment AS SRC ON TRG.ProductCatalogueId = SRC.ProductCatalogueId
AND TRG.ExecAccountId = SRC.ExecAccountId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ProductCatalogueId = SRC.ProductCatalogueId,
  ProductCatalogueSrcId = SRC.ProductCatalogueSrcId,
  ExecAccountId = SRC.ExecAccountId,
  ExecAccountSrcId = SRC.ExecAccountSrcId,
  Country = SRC.Country,
  Source = SRC.Source,
  CreatedDate = SRC.CreatedDate,
  LastModifiedDate = SRC.LastModifiedDate,
  ETLDate = SRC.ETLDate,
  SourceFile = SRC.SourceFile,
  DQ = NULL,
  DQR = NULL
  WHEN NOT MATCHED THEN
INSERT
  (
    ProductCatalogueId,
    ProductCatalogueSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Country,
    Source,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    SourceFile,
    DQ,
    DQR
  )
VALUES
  (
    SRC.ProductCatalogueId,
    SRC.ProductCatalogueSrcId,
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );