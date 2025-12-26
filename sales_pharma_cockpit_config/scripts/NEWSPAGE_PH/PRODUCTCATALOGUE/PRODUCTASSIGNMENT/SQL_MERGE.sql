MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productcatalogue_productassignment as TRG USING stage_product_catalogue_productassignment AS SRC ON TRG.ProductCatalogueId = SRC.ProductCatalogueId
AND TRG.ExecProductId = SRC.ExecProductId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ProductCatalogueId = SRC.ProductCatalogueId,
  ProductCatalogueSrcId = SRC.ProductCatalogueSrcId,
  ExecProductId = SRC.ExecProductId,
  ExecProductSrcId = SRC.ExecProductSrcId,
  MinDiscPerc = SRC.MinDiscPerc,
  MaxDiscPerc = SRC.MaxDiscPerc,
  MinFoc = SRC.MinFoc,
  MaxFoc = SRC.MaxFoc,
  MaxRepDiscPerc = SRC.MaxRepDiscPerc,
  MinOrderQuantity = SRC.MinOrderQuantity,
  MaxOrderQuantity = SRC.MaxOrderQuantity,
  ExcludeMinOrderValue = SRC.ExcludeMinOrderValue,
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
    ExecProductId,
    ExecProductSrcId,
    MinDiscPerc,
    MaxDiscPerc,
    MinFoc,
    MaxFoc,
    MaxRepDiscPerc,
    MinOrderQuantity,
    MaxOrderQuantity,
    ExcludeMinOrderValue,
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
    SRC.ExecProductId,
    SRC.ExecProductSrcId,
    SRC.MinDiscPerc,
    SRC.MaxDiscPerc,
    SRC.MinFoc,
    SRC.MaxFoc,
    SRC.MaxRepDiscPerc,
    SRC.MinOrderQuantity,
    SRC.MaxOrderQuantity,
    SRC.ExcludeMinOrderValue,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );