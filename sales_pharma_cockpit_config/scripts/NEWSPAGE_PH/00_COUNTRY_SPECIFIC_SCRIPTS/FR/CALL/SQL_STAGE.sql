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
  -- CONCAT_WS('_', calls.Source, calls.Country, inf.Infarmed, inf.POSCode) AS ExecAccountId,
  -- CONCAT_WS('_', inf.Infarmed, inf.POSCode) AS ExecAccountSrcId,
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
  CASE WHEN calls.CallDuration > 120 THEN NULL ELSE calls.CallDuration END AS CallDuration, --limiting call duration: call should not take more than 2 hours
  calls.IsParentCall,  
  ath.SalesTerritoryId, 
  ath.SalesTerritorySrcId,   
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
-- INNER JOIN (SELECT DISTINCT POSCode, Infarmed, CompanyCode, ROW_NUMBER() OVER (PARTITION BY (POSCode, CompanyCode) ORDER BY (date_id) DESC) as rn FROM DEDUP_DIM_ACCOUNT_2) inf ON inf.rn = 1 AND calls.Country = inf.CompanyCode AND calls.ExecAccountSrcId = inf.POSCode
INNER JOIN (SELECT * FROM $environment.sales_pharma_cockpit_gold.mart_account_2 WHERE Country IN $countries AND Source ='$source' AND islatest=True) acc ON calls.ExecAccountId = acc.ExecAccountId -- AND calls.Country = acc.Country
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2 ath ON ath.ExecAccountId = calls.ExecAccountId AND calls.CallDateKey BETWEEN ath.StartDate AND ath.EndDate;