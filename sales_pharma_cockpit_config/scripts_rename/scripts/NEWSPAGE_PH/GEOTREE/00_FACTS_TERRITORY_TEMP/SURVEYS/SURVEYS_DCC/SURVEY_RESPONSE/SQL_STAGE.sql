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
    WHEN e.AnsType = 'M' THEN CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.TxnKey, e.QuesCd, e.AnsCd)
    ELSE CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.TxnKey, e.QuesCd)
  END AS QuestionResponseId,
  CASE
    WHEN e.AnsType = 'M' THEN CONCAT_WS('_', e.TxnKey, e.QuesCd, e.AnsCd)
    ELSE CONCAT_WS('_', e.TxnKey, e.QuesCd)
  END AS QuestionResponseSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, REPLACE(e.SrvyCd, ' ', ''), e.QuesCd) AS SurveyQuestionId,
  CONCAT_WS('_', e.SrvyCd, e.QuesCd) AS SurveyQuestionSrcId,
  NULL AS SurveyTargetId,
  NULL AS SurveyTargetSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.SalesRepCode) AS SalesRepId,
  e.SalesRepCode AS SalesRepSrcId,
  CASE
    WHEN geo.NodeId IS NOT NULL THEN CONCAT('Newspage_PH', '_', e.CompanyCode, '_', geo.NodeId)
    ELSE CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.SalesRepCode)
  END AS SalesTerritoryId,  
  CASE
    WHEN geo.NodeId IS NOT NULL THEN geo.NodeId
    ELSE e.SalesRepCode
  END AS SalesTerritorySrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.VisitID) AS CallId,
  e.VisitID AS CallSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.POSCode) AS AccountId,
  e.POSCode AS AccountSrcId,
  e.CompanyCode AS Country,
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
    WHEN (e.AnsType = 'E' AND e.AnsFrmt = 'N') OR e.AnsType = 'P' THEN e.AnsCd
    ELSE NULL
  END AS Score,
  e.AnsCd AS SurveyResponseCode,
--   Txt1 AS SurveyResponse,
  e.AnsDesc AS SurveyResponse,
  NULL AS SystemModstamp,
  NULL AS Type,
  CAST(e.CreateDt AS TIMESTAMP) as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(e.date_id, 4), '-', SUBSTRING(e.date_id, 5, 2), '-', RIGHT(e.date_id, 2)) AS DATE)) as LastModifiedDate,
  e.SourceFile
FROM newspage_ph_dcc_details_extended e
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON e.CompanyCode = geo.CompanyCode AND e.POSCode = geo.POSCode
WHERE e.SubCd IS NULL
  UNION ALL
SELECT -- child question response
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.TxnKey, e.QuesCd, e.SubCd) AS QuestionResponseId,
  CONCAT_WS('_', e.TxnKey, e.QuesCd, e.SubCd) AS QuestionResponseSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, REPLACE(e.SrvyCd, ' ', ''), e.QuesCd, e.SubCd) AS SurveyQuestionId,
  CONCAT_WS('_', e.SrvyCd, e.QuesCd, e.SubCd) AS SurveyQuestionSrcId,
  NULL AS SurveyTargetId,
  NULL AS SurveyTargetSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.SalesRepCode) AS SalesRepId,
  e.SalesRepCode AS SalesRepSrcId,
  CASE
    WHEN geo.NodeId IS NOT NULL THEN CONCAT('Newspage_PH', '_', e.CompanyCode, '_', geo.NodeId)
    ELSE CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.SalesRepCode)
  END AS SalesTerritoryId,  
  CASE
    WHEN geo.NodeId IS NOT NULL THEN geo.NodeId
    ELSE e.SalesRepCode
  END AS SalesTerritorySrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.VisitID) AS CallId,
  e.VisitID AS CallSrcId,
  CONCAT_WS('_', 'Newspage_PH', e.CompanyCode, e.POSCode) AS AccountId,
  e.POSCode AS AccountSrcId,
  e.CompanyCode AS Country,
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
    WHEN (e.AnsType = 'E' AND e.AnsFrmt = 'N') OR e.AnsType = 'P' THEN e.AnsCd
    ELSE NULL
  END AS Score,
  e.AnsCd AS SurveyResponseCode,
--   Txt1 AS SurveyResponse,
  e.AnsDesc AS SurveyResponse,
  NULL AS SystemModstamp,
  NULL AS Type,
  CAST(e.CreateDt AS TIMESTAMP) as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(e.date_id, 4), '-', SUBSTRING(e.date_id, 5, 2), '-', RIGHT(e.date_id, 2)) AS DATE)) as LastModifiedDate,
  e.SourceFile
FROM newspage_ph_dcc_details_extended e
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON e.CompanyCode = geo.CompanyCode AND e.POSCode = geo.POSCode
WHERE e.SubCd IS NOT NULL;