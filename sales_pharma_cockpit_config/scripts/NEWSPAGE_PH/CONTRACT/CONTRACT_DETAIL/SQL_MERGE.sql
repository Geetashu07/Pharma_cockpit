MERGE INTO $environment.sales_pharma_cockpit_gold.mart_contract_detail as TRG USING stage_contract_detail AS SRC ON TRG.ContractId = SRC.ContractId
and TRG.CallId = SRC.CallId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ContractId = SRC.ContractId,
  ContractSrcId = SRC.ContractSrcId,
  ExecAccountId = SRC.ExecAccountId,
  ExecAccountSrcId = SRC.ExecAccountSrcId,
  SalesRepId = SRC.SalesRepId,
  SalesRepSrcId = SRC.SalesRepSrcId,
  CallId = SRC.CallId,
  CallSrcId = SRC.CallSrcId,
  TermDescription = SRC.TermDescription,
  TermAgreementStatus = SRC.TermAgreementStatus,
  ContractDate = SRC.ContractDate,
  ContractDateKey = SRC.ContractDateKey,
  Country = SRC.Country,
  Source = SRC.Source,
  SourceFile = SRC.SourceFile,
  LastModifiedDate = SRC.LastModifiedDate,
  ETLDate = SRC.ETLDate,
  DQ = NULL,
  DQR = NULL
  WHEN NOT MATCHED THEN
INSERT
  (
    ContractId,
    ContractSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    CallId,
    CallSrcId,
    TermDescription,
    TermAgreementStatus,
    ContractDate,
    ContractDateKey,
    Country,
    Source,
    SourceFile,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    DQ,
    DQR
  )
VALUES
  (
    SRC.ContractId,
    SRC.ContractSrcId,
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.CallId,
    SRC.CallSrcId,
    SRC.TermDescription,
    SRC.TermAgreementStatus,
    SRC.ContractDate,
    SRC.ContractDateKey,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.DQ,
    SRC.DQR
  )