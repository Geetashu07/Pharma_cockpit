MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productcatalogue as TRG USING stage_product_catalogue AS SRC ON TRG.ProductCatalogueId = SRC.ProductCatalogueId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ProductCatalogueId = SRC.ProductCatalogueId,
  ProductCatalogueSrcId = SRC.ProductCatalogueSrcId,
  ProductCatalogueDescription = SRC.ProductCatalogueDescription,
  StartDate = SRC.StartDate,
  EndDate = SRC.EndDate,
  ImportedFromSAP = SRC.ImportedFromSAP,
  NewCustomerFlag = SRC.NewCustomerFlag,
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
    ProductCatalogueDescription,
    StartDate,
    EndDate,
    ImportedFromSAP,
    NewCustomerFlag,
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
    SRC.ProductCatalogueDescription,
    SRC.StartDate,
    SRC.EndDate,
    SRC.ImportedFromSAP,
    SRC.NewCustomerFlag,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );