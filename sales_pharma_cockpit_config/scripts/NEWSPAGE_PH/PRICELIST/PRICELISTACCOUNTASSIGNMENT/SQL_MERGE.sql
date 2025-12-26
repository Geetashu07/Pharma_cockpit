MERGE INTO $environment.sales_pharma_cockpit_gold.mart_pricelistaccountassignment AS TGT USING STAGE_PRICELISTACCOUNTASSIGNMENT AS SRC ON TGT.PriceListId = SRC.PriceListId
AND TGT.ExecAccountId = SRC.ExecAccountId
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate,
  TGT.SourceFile = SRC.SourceFile
  WHEN NOT MATCHED THEN
INSERT
  (
    PriceListId,
    PriceListSrcId,
    ExecAccountId,
    ExecAccountSrcId,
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
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.Country,
    SRC.Source,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    NULL,
    NULL,
    SRC.SourceFile
  );