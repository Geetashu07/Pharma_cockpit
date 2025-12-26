MERGE INTO $environment.sales_pharma_cockpit_gold.mart_activityimages as TRG 
USING stage_activityimages AS SRC ON TRG.CallId = SRC.CallId
AND TRG.ImageName = SRC.ImageName
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
    ExecAccountId = SRC.ExecAccountId,
    ExecAccountSrcId = SRC.ExecAccountSrcId,
    AccountId = SRC.AccountId,
    AccountSrcId = SRC.AccountSrcId,
    SalesRepId = SRC.SalesRepId,
    SalesRepSrcId = SRC.SalesRepSrcId,
    CallId = SRC.CallId,
    CallSrcId = SRC.CallSrcId,
    ActivityType = SRC.ActivityType,
    ImageName = SRC.ImageName,
    ImageDate = SRC.ImageDate,
    ImageDateKey = SRC.ImageDateKey,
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
    ExecAccountId,
    ExecAccountSrcId,
    AccountId,
    AccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    CallId,
    CallSrcId,
    ActivityType,
    ImageName,
    ImageDate,
    ImageDateKey,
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
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.AccountId,
    SRC.AccountSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.CallId,
    SRC.CallSrcId,
    SRC.ActivityType,
    SRC.ImageName,
    SRC.ImageDate,
    SRC.ImageDateKey,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  )
