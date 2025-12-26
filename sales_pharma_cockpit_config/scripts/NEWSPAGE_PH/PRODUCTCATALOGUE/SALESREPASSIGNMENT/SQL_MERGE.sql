MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productcatalogue_salesrepassignment as TRG USING stage_product_catalogue_salesrepassignment AS SRC ON TRG.ProductCatalogueId = SRC.ProductCatalogueId
AND TRG.SalesRepId = SRC.SalesRepId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ProductCatalogueId = SRC.ProductCatalogueId,
  ProductCatalogueSrcId = SRC.ProductCatalogueSrcId,
  SalesRepId = SRC.SalesRepId,
  SalesRepSrcId = SRC.SalesRepSrcId,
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
    SalesRepId,
    SalesRepSrcId,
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
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );