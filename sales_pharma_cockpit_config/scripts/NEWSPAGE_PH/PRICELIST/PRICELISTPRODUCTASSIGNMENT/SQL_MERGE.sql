MERGE INTO $environment.sales_pharma_cockpit_gold.mart_pricelist AS TGT USING STAGE_PRICELIST AS SRC ON TGT.PriceListId = SRC.PriceListId
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.PriceListSrcId = SRC.PriceListSrcId,
  TGT.StartDate = SRC.StartDate,
  TGT.EndDate = SRC.EndDate,
  TGT.PriceListDesc = SRC.PriceListDesc,
  TGT.ImportedFromSAP = SRC.ImportedFromSAP,
  TGT.IsReturnPriceList = SRC.IsReturnPriceList,
  TGT.ReturnThresholdPerc = SRC.ReturnThresholdPerc,
  TGT.ThresholdValidationType = SRC.ThresholdValidationType,
  TGT.DiscountPerc = SRC.DiscountPerc,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate,
  TGT.SourceFile = SRC.SourceFile
  WHEN NOT MATCHED THEN
INSERT
  (
    PriceListId,
    PriceListSrcId,
    Country,
    Source,
    StartDate,
    EndDate,
    PriceListDesc,
    ImportedFromSAP,
    IsReturnPriceList,
    ReturnThresholdPerc,
    ThresholdValidationType,
    DiscountPerc,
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
    SRC.Country,
    SRC.Source,
    SRC.StartDate,
    SRC.EndDate,
    SRC.PriceListDesc,
    SRC.ImportedFromSAP,
    SRC.IsReturnPriceList,
    SRC.ReturnThresholdPerc,
    SRC.ThresholdValidationType,
    SRC.DiscountPerc,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    NULL,
    NULL,
    SRC.SourceFile
  );

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_pricelistproductassignment AS TGT USING STAGE_PRICELISTPRODUCTASSIGNMENT AS SRC ON TGT.PriceListId = SRC.PriceListId
AND TGT.ExecProductId = SRC.ExecProductId
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.UnitPrice = SRC.UnitPrice,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate,
  TGT.SourceFile = SRC.SourceFile
  WHEN NOT MATCHED THEN
INSERT
  (
    PriceListId,
    PriceListSrcId,
    ExecProductId,
    ExecProductSrcId,
    Country,
    Source,
    UnitPrice,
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
    SRC.ExecProductId,
    SRC.ExecProductSrcId,
    SRC.Country,
    SRC.Source,
    SRC.UnitPrice,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    NULL,
    NULL,
    SRC.SourceFile
  );