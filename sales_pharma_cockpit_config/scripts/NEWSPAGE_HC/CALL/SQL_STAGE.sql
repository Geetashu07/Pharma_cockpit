CREATE OR REPLACE TEMPORARY VIEW staging_call AS   
SELECT
  CompanyCode AS Country,
  Source,
  CONCAT(Source, '_', CompanyCode, '_', VisitKey) AS CallId,
  CONCAT(Source, '_', CompanyCode, '_', VisitKey) AS CallAttendeeId,
  VisitKey AS CallSrcId,
  VisitKey AS CallAttendeeSrcId,
  CONCAT(Source, '_', CompanyCode, '_', VisitKey) AS ParentCallId,
  CONCAT(DATE_FORMAT(VisitDate, 'y'), DATE_FORMAT(VisitDate, 'LL'), DATE_FORMAT(VisitDate, 'dd')) AS CallDateKey,
  CONCAT(Source, '_', CompanyCode, '_', CustomerCode) AS ExecAccountId,
  CustomerCode AS ExecAccountSrcId,
  CONCAT(Source, '_', CompanyCode, '_', SalesRepCode) AS SalesRepId,
  SalesRepCode AS SalesRepSrcId,
  VisitStatus AS CallStatus_LOV,
  TimeIn, 
  TimeOut,
  ROUND((to_unix_timestamp(TimeOut) - to_unix_timestamp(TimeIn)) / 60) AS CallDuration,
  'true' AS IsParentCall,
  'false' AS IsBlitzCall,
  'false' AS IsHCPCall,
  TimeInLatitude AS Latitude,
  TimeInLongitude AS Longitude,
  'false' AS IsCLMDetail,
  'false' AS IsSampled,
  'Account Call' AS EventType_LOV,
  'Face to Face' AS CallType_LOV,
  'false' AS IsCLM_LOV,
  'Call Report' AS DetailingType_LOV,
  'false' AS IsKeyMessage,
  0 AS IsDeleted,
  Source_Filename AS SourceFile,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
  CURRENT_TIMESTAMP() AS ETLDate
FROM dedup_RB01_VISITEXEC;

CREATE OR REPLACE TEMPORARY VIEW POSCode_data_issues AS
SELECT *, ROW_NUMBER() OVER (PARTITION BY (POSCode) ORDER BY NodeId DESC) AS POSCode_rownum
FROM dedup_RB02_GEOTREE
WHERE POSCode IN 
  (SELECT POSCode
  FROM dedup_RB02_GEOTREE
  WHERE POSCode IS NOT NULL
  GROUP BY POSCode
  HAVING COUNT(1) > 1);

CREATE OR REPLACE TEMPORARY VIEW dedup_RB02_GEOTREE_clean AS
(SELECT tree.*
FROM dedup_RB02_GEOTREE tree
LEFT JOIN POSCODE_data_issues issues ON tree.POSCode = issues.POSCode AND tree.NodeId = issues.NodeId AND issues.POSCode_rownum > 1
WHERE issues.POSCode IS NULL);

CREATE OR REPLACE TEMPORARY VIEW staging_final AS
SELECT
  calls.Country, 
  calls.Source, 
  calls.CallId,
  calls.CallAttendeeId, 
  calls.CallSrcId,
  calls.CallAttendeeSrcId,
  calls.ParentCallId,
  calls.CallDateKey, 
  calls.ExecAccountId, 
  calls.ExecAccountSrcId, 
  calls.SalesRepId, 
  calls.SalesRepSrcId, 
  calls.IsDeleted,
  calls.CallStatus_LOV,
  calls.EventType_LOV,
  calls.CallType_LOV,
  calls.IsCLM_LOV,
  calls.DetailingType_LOV,
  calls.IsKeyMessage, 
  calls.TimeIn as CallStartTime,
  calls.TimeOut as CallEndTime,
  CASE WHEN calls.CallDuration > 120 THEN NULL ELSE calls.CallDuration END AS CallDuration, --limiting call duration: call should not take more then 2 hours
  calls.IsParentCall,  
  CONCAT(calls.Source, '_', tree.CompanyCode, '_', tree.NodeId) As SalesTerritoryId, 
  tree.NodeId As SalesTerritorySrcId,   
  tree.NodeDesc AS TerritoryName,   
  calls.IsBlitzCall, 
  calls.IsHCPCall, 
  calls.Latitude, 
  calls.Longitude, 
  calls.IsCLMDetail, 
  calls.IsSampled,
  calls.SourceFile,
  calls.CreatedDate, 
  calls.LastModifiedDate, 
  calls.ETLDate
FROM staging_call calls
INNER JOIN (SELECT * FROM $environment.sales_pharma_cockpit_gold.mart_account_2 WHERE Country IN $countries AND Source ='$source' AND islatest=True) acc ON calls.ExecAccountId = acc.ExecAccountId AND calls.Country = acc.Country
LEFT JOIN dedup_RB02_GEOTREE_clean tree ON calls.ExecAccountSrcId = tree.POSCode;