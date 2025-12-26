CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_VISITEXEC AS
SELECT * FROM (
SELECT *, row_number() OVER (PARTITION BY VisitKey,CompanyCode  ORDER BY date_id DESC, date_id_time DESC) as rn 
  FROM (
               SELECT CompanyCode
                      , PartnerCode
                      , UPPER(SalesRepCode) AS SalesRepCode
                      , TruckCode
                      , CustomerCode
                      , VisitDate
                      , VisitKey
                      , VisitStatus
                      , VisitCycleCode
                      , VisitType
                      , VisitTypeDesc
                      , TimeIn
                      , TimeOut
                      , ReasonCode
                      , ReasonDesc
                      , TimeInLatitude
                      , TimeInLongitude
                      , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
                      , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
               	 , source_filename
                      , '$source' AS Source
                  FROM LAND_RB01_VISITEXEC)
                  )
  WHERE rn = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_call AS   
SELECT CompanyCode AS Country
       , Source
       , CONCAT(Source, '_', CompanyCode, '_', VisitKey) AS CallId
       , CONCAT(Source, '_', CompanyCode, '_', VisitKey) AS CallAttendeeId
       , VisitKey AS CallSrcId
       , VisitKey AS CallAttendeeSrcId
       , NULL AS ParentCallId
       , CONCAT(DATE_FORMAT(VisitDate, 'y'), DATE_FORMAT(VisitDate, 'LL'), DATE_FORMAT(VisitDate, 'dd')) AS CallDateKey
       , CONCAT(Source, '_', CompanyCode, '_', CustomerCode) AS ExecAccountId
       , CustomerCode AS ExecAccountSrcId
       , CONCAT(Source, '_', CompanyCode, '_', SalesRepCode) AS SalesRepId
       , SalesRepCode AS SalesRepSrcId
       , CONCAT(Source, '_', CompanyCode, '_', SalesRepCode) AS SalesterritoryId
       , SalesRepCode AS SalesterritorySrcId
       , VisitStatus AS CallStatus_LOV
       , TimeIn AS CallStartTime
       , TimeOut AS CallEndTime
       , ROUND((to_unix_timestamp(TimeOut) - to_unix_timestamp(TimeIn)) / 60) AS CallDuration
       , ReasonDesc
       , 1 AS IsParentCall
       , NULL AS IsBlitzCall
       , NULL AS IsHCPCall
       , TimeInLatitude AS Latitude
       , TimeInLongitude AS Longitude
       , NULL AS IsCLMDetail
       , NULL AS IsSampled
       , VisitTypeDesc AS EventType_LOV
       , VisitTypeDesc AS CallType_LOV
       , NULL AS IsCLM_LOV
       , NULL AS DetailingType_LOV
       , NULL AS IsKeyMessage
       , 0 AS IsDeleted
       , Source_Filename AS SourceFile
       , TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate
       , TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate
       , CURRENT_TIMESTAMP() AS ETLDate
FROM dedup_RB01_VISITEXEC;