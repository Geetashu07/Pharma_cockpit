CREATE OR REPLACE TEMPORARY VIEW newspage_ph_dcc_survey_dedup AS
SELECT *
FROM 
  (SELECT *, ROW_NUMBER() OVER(PARTITION BY CompanyCode, SrvyCd ORDER BY date_id DESC) AS RN_survey
  FROM newspage_ph_dcc_header)
WHERE RN_survey = 1;

CREATE OR REPLACE TEMPORARY VIEW survey_staging AS
SELECT
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', '')) AS SurveyId,
  SrvyCd AS SurveySrcId,
  EfftEndDt AS EndDate,
  NULL AS ExecProductId,
  NULL AS ExecProductSrcId,
  NULL AS SalesRepId,
  NULL AS SalesRepSrcId,
  EfftStrtDt AS StartDate,
  CompanyCode AS Country,
  'Newspage_PH' AS Source,
  NULL AS AccountTypes, 
  NULL AS AssignmentType, 
  NULL AS Autotarget, 
  NULL AS CalculateCustomScore, 
  NULL AS Channels, 
  NULL AS CreatedById, 
  NULL AS CurrencyIsoCode, 
  NULL AS dateInserted, 
  NULL AS EnableEmployeeComment, 
  NULL AS ExternalID, 
  NULL AS IsExpired, 
  NULL AS IsLocked, 
  NULL AS Language, 
  NULL AS LastModifiedById, 
  NULL AS LastReferencedDate, 
  NULL AS LastViewedDate, 
  NULL AS Lock, 
  MaxVal AS MaxScore, 
  NULL AS MayEdit, 
  MinVal AS MinScore, 
  NULL AS Opened, 
  NULL AS ProfilingSurvey, 
  NULL AS RecordTypeId, 
  'Published_vod' AS Status, 
  SrvyDesc AS SurveyName,
  NULL AS SystemModstamp,
  CURRENT_TIMESTAMP() as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) as LastModifiedDate, 
  SourceFile,
  date_id
FROM newspage_ph_dcc_survey_dedup
WHERE QuesCd IS NOT NULL