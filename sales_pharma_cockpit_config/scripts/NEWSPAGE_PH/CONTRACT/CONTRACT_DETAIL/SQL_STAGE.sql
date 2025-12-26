CREATE OR REPLACE TEMPORARY VIEW stage_contract_detail AS
SELECT
  concat_ws(
    '_', 'Newspage_PH', CompanyCode, PartnerCode, ContractCode, TermCode, POSCode
  ) as ContractId,
  concat_ws('_', ContractCode, TermCode, POSCode) as ContractSrcId,
  concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) as ExecAccountId,
  POSCode as ExecAccountSrcId,
  concat_ws('_', 'Newspage_PH', CompanyCode, SalesRepCode) as SalesRepId,
  SalesRepCode as SalesRepSrcId,
  concat_ws('_', 'Newspage_PH', CompanyCode, VisitKey) as CallId,
  VisitKey as CallSrcId,
  TermDesc as TermDescription,
  if(TermAgreementStatus = 'Y', 1, 0) as TermAgreementStatus,
  TO_TIMESTAMP(regexp_replace(ContractSignDate, ' +', ' '), 'MMM d yyyy hh:mma') as ContractDate,
  DATE_FORMAT(
    TO_TIMESTAMP(regexp_replace(ContractSignDate, ' +', ' '), 'MMM d yyyy hh:mma'), 'yyyyMMdd'
  ) as ContractDateKey,
  CompanyCode as Country,
  Source,
  CURRENT_TIMESTAMP() as CreatedDate,
  CURRENT_TIMESTAMP() as ETLDate,
  CURRENT_TIMESTAMP() as LastModifiedDate,
  source_filename as SourceFile,
  null as DQ,
  null as DQR
FROM
  dedup_RB02_CONTRACT_DETAIL