CREATE OR REPLACE TEMPORARY VIEW staging_routeplan AS    
SELECT 
  Source,
  CONCAT(Source, '_', CompanyCode, '_', VisitCycleCode, '_', CustomerCode, '_', UPPER(SalesRepCode), '_', REPLACE(VisitDate, '-', '')) AS RoutePlanId, 
  CONCAT(VisitCycleCode, '_', CustomerCode, '_', UPPER(SalesRepCode), '_', REPLACE(VisitDate, '-', '')) AS RoutePlanSrcId, 
  CONCAT(Source, '_', CompanyCode,'_', REPLACE(VisitCycleDesc, ' ', '_'), '_', UPPER(SalesRepCode)) AS RouteId,
  CONCAT(VisitCycleDesc, '_', UPPER(SalesRepCode)) AS RouteSrcId,
  CompanyCode AS Country, 
  CONCAT(Source, '_', CompanyCode, '_', UPPER(SalesRepCode)) AS SalesRepId, 
  UPPER(SalesRepCode) AS SalesRepSrcId,
  CONCAT(Source, '_', CompanyCode, '_', CustomerCode) AS ExecAccountId, 
  CustomerCode AS ExecAccountSrcId, 
  0 AS IsDeleted,
  TO_TIMESTAMP(VisitDate) AS VisitDate,
  REPLACE(VisitDate, '-', '') AS VisitDateKey,
  VisitConfirmationStatus,
  Source_Filename AS SourceFile,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
  CURRENT_TIMESTAMP() AS ETLDate,
  ROW_NUMBER() OVER (PARTITION BY (CompanyCode, VisitCycleCode, CustomerCode, UPPER(SalesRepCode), VisitDate) ORDER BY date_id DESC) AS rownum
FROM dedup_RB01_VISITPLAN
WHERE CustomerCode IS NOT NULL;

CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT * FROM staging_routeplan WHERE rownum = 1