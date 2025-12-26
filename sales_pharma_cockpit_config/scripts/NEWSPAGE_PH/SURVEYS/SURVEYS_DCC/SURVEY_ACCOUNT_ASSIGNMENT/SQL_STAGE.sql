CREATE OR REPLACE TEMPORARY VIEW stage_surveyaccountassignment AS
SELECT
  concat_ws('_', Source, CompanyCode, replace(SrvyCd, ' ', '')) AS SurveyId,
  replace(SrvyCd, ' ', '') AS SurveySrcId,
  concat_ws('_', Source, CompanyCode, POSCode) AS ExecAccountId,
  POSCode AS ExecAccountSrcId,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  dedup_RB01_DCC_CUST_ASSIGNMENT;