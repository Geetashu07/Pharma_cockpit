MERGE INTO $environment.sales_pharma_cockpit_gold.mart_distributoraccount AS TRG
USING staging_distributoraccount AS SRC
ON TRG.DistributorAccountId = SRC.DistributorAccountId
AND TRG.AccountSrcId = SRC.AccountSrcId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
    ExecAccountId = SRC.ExecAccountId,
    ExecAccountSrcId = SRC.ExecAccountSrcId,
    AccountId = SRC.AccountId,
    AccountSrcId = SRC.AccountSrcId,
    DistributorCode = SRC.DistributorCode,
    DistributorAccountId = SRC.DistributorAccountId,
    DistributorAccountSrcId = SRC.DistributorAccountSrcId,
    DefaultDistributorFlag = SRC.DefaultDistributorFlag,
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
    DistributorCode,
    DistributorAccountId,
    DistributorAccountSrcId,
    DefaultDistributorFlag,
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
    SRC.DistributorCode,
    SRC.DistributorAccountId,
    SRC.DistributorAccountSrcId,
    SRC.DefaultDistributorFlag,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );
