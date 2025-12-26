CREATE OR REPLACE TEMPORARY VIEW newspage_ph_dcc_details_extended AS
SELECT d.*, h.SrvyCd, h.AnsType, h.AnsFrmt, h.POSCode, h.SalesRepCode
FROM newspage_ph_dcc_details d
LEFT JOIN newspage_ph_dcc_header h 
  ON d.CompanyCode = h.CompanyCode 
  AND d.TxnKey = h.TxnKey 
  AND d.QuesCd = h.QuesCd 
  AND COALESCE(h.SubCd, 'no_data') = COALESCE(d.SubCd, 'no_data');

CREATE OR REPLACE TEMPORARY VIEW survey_response AS  
-- important! Grid survey type (SubCd is not null) does not have multiple choice answer, so we don't need to add 'AnsCode' to the primary key
SELECT -- parent question response
  CASE
    WHEN AnsType IN ('M', 'I') OR AnsType IS NULL THEN CONCAT('Newspage_PH', '_', CompanyCode, '_', TxnKey, '_', QuesCd, COALESCE(CONCAT('_', AnsCd), ''))
    ELSE CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnKey, QuesCd)
  END AS QuestionResponseId,
  CASE
    WHEN AnsType IN ('M', 'I') OR AnsType IS NULL THEN CONCAT(TxnKey, '_', QuesCd, COALESCE(CONCAT('_', AnsCd), ''))
    ELSE CONCAT_WS('_', TxnKey, QuesCd)
  END AS QuestionResponseSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', ''), QuesCd) AS SurveyQuestionId,
  CONCAT_WS('_', SrvyCd, QuesCd) AS SurveyQuestionSrcId,
  NULL AS SurveyTargetId,
  NULL AS SurveyTargetSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, SalesRepCode) AS SalesRepId,
  SalesRepCode AS SalesRepSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, SalesRepCode) AS SalesTerritoryId,
  SalesRepCode AS SalesTerritorySrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, VisitID) AS CallId,
  VisitID AS CallSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, POSCode) AS AccountId,
  POSCode AS AccountSrcId,
  CompanyCode AS Country,
  'Newspage_PH' AS Source,
  NULL AS AdditionalComment,
  NULL AS CreatedById,
  NULL AS CurrencyIsoCode,
  NULL AS Date,
  NULL AS ExternalId,
  NULL AS InactiveCondition,
  NULL AS IsLocked,
  NULL AS LastModifiedById,
  NULL AS MaxScore,
  NULL AS MayEdit,
  NULL AS RecordTypeId,
  NULL AS Required,
  CASE
    WHEN (AnsType = 'E' AND AnsFrmt = 'N') OR AnsType = 'P' THEN AnsCd
    ELSE NULL
  END AS Score,
  AnsCd AS SurveyResponseCode,
--   Txt1 AS SurveyResponse,
  AnsDesc AS SurveyResponse,
  NULL AS SystemModstamp,
  NULL AS Type,
  CAST(CreateDt AS TIMESTAMP) as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) as LastModifiedDate,
  SourceFile
FROM newspage_ph_dcc_details_extended
WHERE SubCd IS NULL
  UNION ALL
SELECT -- child question response
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnKey, QuesCd, SubCd) AS QuestionResponseId,
  CONCAT_WS('_', TxnKey, QuesCd, SubCd) AS QuestionResponseSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', ''), QuesCd, SubCd) AS SurveyQuestionId,
  CONCAT_WS('_', SrvyCd, QuesCd, SubCd) AS SurveyQuestionSrcId,
  NULL AS SurveyTargetId,
  NULL AS SurveyTargetSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, SalesRepCode) AS SalesRepId,
  SalesRepCode AS SalesRepSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, SalesRepCode) AS SalesTerritoryId,
  SalesRepCode AS SalesTerritorySrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, VisitID) AS CallId,
  VisitID AS CallSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, POSCode) AS AccountId,
  POSCode AS AccountSrcId,
  CompanyCode AS Country,
  'Newspage_PH' AS Source,
  NULL AS AdditionalComment,
  NULL AS CreatedById,
  NULL AS CurrencyIsoCode,
  NULL AS Date,
  NULL AS ExternalId,
  NULL AS InactiveCondition,
  NULL AS IsLocked,
  NULL AS LastModifiedById,
  NULL AS MaxScore,
  NULL AS MayEdit,
  NULL AS RecordTypeId,
  NULL AS Required,
  CASE
    WHEN (AnsType = 'E' AND AnsFrmt = 'N') OR AnsType = 'P' THEN AnsCd
    ELSE NULL
  END AS Score,
  AnsCd AS SurveyResponseCode,
--   Txt1 AS SurveyResponse,
  AnsDesc AS SurveyResponse,
  NULL AS SystemModstamp,
  NULL AS Type,
  CAST(CreateDt AS TIMESTAMP) as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) as LastModifiedDate,
  SourceFile
FROM newspage_ph_dcc_details_extended
WHERE SubCd IS NOT NULL