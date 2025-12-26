MERGE INTO $environment.sales_pharma_cockpit_gold.mart_pricelistproductcatalogueassignment AS TGT USING STAGE_PRICELISTPRODUCTCATALOGUEASSIGNMENT AS SRC ON TGT.PriceListId = SRC.PriceListId
AND TGT.ProductCatalogueId = SRC.ProductCatalogueId
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.PriceListSrcId = SRC.PriceListSrcId,
  TGT.ProductCatalogueSrcId = SRC.ProductCatalogueSrcId,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate,
  TGT.SourceFile = SRC.SourceFile
  WHEN NOT MATCHED THEN
INSERT
  (
    PriceListId,
    PriceListSrcId,
    ProductCatalogueId,
    ProductCatalogueSrcId,
    Country,
    Source,
    LastModifiedDate,
    ETLDate,
    CreatedDate,
    DQ,
    DQR,
    SourceFile
  )
VALUES
  (
    SRC.PriceListId,
    SRC.PriceListSrcId,
    SRC.ProductCatalogueId,
    SRC.ProductCatalogueSrcId,
    SRC.Country,
    SRC.Source,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    NULL,
    NULL,
    SRC.SourceFile
  );