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
  calls.CallStartTime, 
  calls.CallEndTime,
  CASE WHEN calls.CallDuration > 120 THEN NULL ELSE calls.CallDuration END AS CallDuration, --limiting call duration: call should not take more then 2 hours
  calls.ReasonDesc,
  calls.IsParentCall,
  CASE
    WHEN geo.NodeId IS NOT NULL THEN CONCAT(calls.Source, '_', calls.Country, '_', geo.NodeId)
    ELSE calls.SalesTerritoryId
  END AS SalesTerritoryId,  
  CASE
    WHEN geo.NodeId IS NOT NULL THEN geo.NodeId
    ELSE calls.SalesTerritorySrcId
  END AS SalesTerritorySrcId,
  NULL AS TerritoryName,   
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
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON calls.Country = geo.CompanyCode AND calls.ExecAccountSrcId = geo.POSCode;