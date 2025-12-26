MERGE INTO $environment.sales_pharma_cockpit_gold.mart_storecheckaccountassignment AS TGT USING STAGE_STORECHECKACCOUNTASSIGNMENT AS SRC ON TGT.StoreCheckId = SRC.StoreCheckId
AND TGT.ExecAccountId = SRC.ExecAccountId
AND TGT.LocationCode = SRC.LocationCode
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.SourceFile = SRC.SourceFile,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate
  WHEN NOT MATCHED THEN
INSERT
  (
    ExecAccountId,
    ExecAccountSrcId,
    StoreCheckId,
    StoreCheckSrcId,
    Country,
    Source,
    LocationCode,
    LastModifiedDate,
    ETLDate,
    CreatedDate,
    SourceFile,
    DQ,
    DQR
  )
VALUES
  (
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.StoreCheckId,
    SRC.StoreCheckSrcId,
    SRC.Country,
    SRC.Source,
    SRC.LocationCode,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    SRC.SourceFile,
    NULL,
    NULL
  );

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_storecheck AS TGT USING STAGE_STORECHECK AS SRC ON TGT.StoreCheckId = SRC.StoreCheckId
AND TGT.Country = SRC.Country
AND TGT.Country in $countries
AND TGT.Source = '$source'
WHEN MATCHED THEN
UPDATE
SET
  TGT.StartDate = SRC.StartDate,
  TGT.EndDate = SRC.EndDate,
  TGT.StoreCheckDesc = SRC.StoreCheckDesc,
  TGT.Status = SRC.Status,
  TGT.SourceFile = SRC.SourceFile,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate
  WHEN NOT MATCHED THEN
INSERT
  (
    StoreCheckId,
    StoreCheckSrcId,
    Country,
    Source,
    StartDate,
    EndDate,
    StoreCheckDesc,
    Status,
    LastModifiedDate,
    ETLDate,
    CreatedDate,
    SourceFile,
    DQ,
    DQR
  )
VALUES
  (
    SRC.StoreCheckId,
    SRC.StoreCheckSrcId,
    SRC.Country,
    SRC.Source,
    SRC.StartDate,
    SRC.EndDate,
    SRC.StoreCheckDesc,
    SRC.Status,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CreatedDate,
    SRC.SourceFile,
    NULL,
    NULL
  )