MERGE INTO $environment.sales_pharma_cockpit_gold.mart_bestvisittime AS TRG
USING staging_bestvisittime AS SRC
ON TRG.SlotId = SRC.SlotId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
    ExecAccountId = SRC.ExecAccountId,
    ExecAccountSrcId = SRC.ExecAccountSrcId,
    AccountId = SRC.AccountId,
    AccountSrcId = SRC.AccountSrcId,
    SalesRepId = SRC.SalesRepId,
    SalesRepSrcId = SRC.SalesRepSrcId,
    SlotId = SRC.SlotId,
    WorkDay = SRC.WorkDay,
    AllDay = SRC.AllDay,
    StartTime = SRC.StartTime,
    EndTime = SRC.EndTime,
    Country = SRC.Country,
    Source = SRC.Source,
    CreatedDate = SRC.CreatedDate,
    LastModifiedDate = SRC.LastModifiedDate,
    ETLDate = SRC.ETLDate,
    SourceFile = SRC.SourceFile,
    DQ = SRC.DQ,
    DQR = SRC.DQR
WHEN NOT MATCHED THEN
INSERT
  (
    ExecAccountId,
    ExecAccountSrcId,
    AccountId,
    AccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    SlotId,
    WorkDay,
    AllDay,
    StartTime,
    EndTime,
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
    SRC.SlotId,
    SRC.WorkDay,
    SRC.AllDay,
    SRC.StartTime,
    SRC.EndTime,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );

