CREATE OR REPLACE TEMPORARY VIEW stage_contract_master AS
SELECT
  ContractId,
  ContractSrcId,
  ContractCode,
  ContractDescription,
  StartDate,
  EndDate,
  IF(EndDate < CURRENT_DATE(), 'Inactive', ContractStatus) as ContractStatus,
  TermCode,
  TermDescription,
  NationalCode,
  Country,
  Source,
  CreatedDate,
  ETLDate,
  LastModifiedDate,
  SourceFile,
  DQ,
  DQR
FROM
  (
    SELECT
      concat_ws(
        '_', Source, CompanyCode, PartnerCode, ContractCode, TermCode, POSCode
      ) as ContractId,
      concat_ws('_', ContractCode, TermCode, POSCode) as ContractSrcId,
      ContractCode,
      ContractDesc as ContractDescription,
      StartDate,
      EndDate,
      IF(ContractStatus = 'I', 'Inactive', 'Active') as ContractStatus,
      TermCode,
      TermDesc as TermDescription,
      NationalCode,
      CompanyCode as Country,
      Source,
      CURRENT_TIMESTAMP() as CreatedDate,
      CURRENT_TIMESTAMP() as ETLDate,
      CURRENT_TIMESTAMP() as LastModifiedDate,
      source_filename as SourceFile,
      null as DQ,
      null as DQR
    FROM
      dedup_RB01_CONTRACT_MASTER
  )