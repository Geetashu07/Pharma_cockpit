MERGE INTO $environment.sales_pharma_cockpit_gold.mart_contract_master as TRG USING stage_contract_master AS SRC ON TRG.ContractId = SRC.ContractId
AND TRG.Source = '$source'
AND TRG.Country in $countries
AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  ContractId = SRC.ContractId,
  ContractSrcId = SRC.ContractSrcId,
  ContractCode = SRC.ContractCode,
  ContractDescription = SRC.ContractDescription,
  StartDate = SRC.StartDate,
  EndDate = SRC.EndDate,
  ContractStatus = SRC.ContractStatus,
  TermCode = SRC.TermCode,
  TermDescription = SRC.TermDescription,
  NationalCode = SRC.NationalCode,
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
    ContractCode,
    ContractDescription,
    StartDate,
    EndDate,
    ContractStatus,
    TermCode,
    TermDescription,
    NationalCode,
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
    SRC.ContractCode,
    SRC.ContractDescription,
    SRC.StartDate,
    SRC.EndDate,
    SRC.ContractStatus,
    SRC.TermCode,
    SRC.TermDescription,
    SRC.NationalCode,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.DQ,
    SRC.DQR
  )