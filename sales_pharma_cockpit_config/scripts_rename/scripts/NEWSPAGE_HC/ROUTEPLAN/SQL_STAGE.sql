CREATE OR REPLACE TEMPORARY VIEW staging_routeplan AS    
SELECT 
  '$source' AS Source,
  CONCAT('$source', '_', CompanyCode, '_', VisitCycleCode, '_', CustomerCode, '_', SalesRepCode, '_', REPLACE(VisitDate, '-', '')) AS RoutePlanId, 
  CONCAT(VisitCycleCode, '_', CustomerCode, '_', SalesRepCode, '_', REPLACE(VisitDate, '-', '')) AS RoutePlanSrcId, 
  CONCAT('$source', '_', CompanyCode,'_', REPLACE(VisitCycleDesc, ' ', '_'), '_', SalesRepCode) AS RouteId,
  CONCAT(VisitCycleDesc, '_', SalesRepCode) AS RouteSrcId,
  CompanyCode AS Country, 
  CONCAT('$source', '_', CompanyCode, '_', SalesRepCode) AS SalesRepId, 
  SalesRepCode AS SalesRepSrcId,
  CONCAT('$source', '_', CompanyCode, '_', CustomerCode) AS ExecAccountId, 
  CustomerCode AS ExecAccountSrcId, 
  0 AS IsDeleted,
  TO_TIMESTAMP(VisitDate) AS VisitDate,
  REPLACE(VisitDate, '-', '') AS VisitDateKey,
  Source_Filename AS SourceFile,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
  CURRENT_TIMESTAMP() AS ETLDate
FROM dedup_RB01_VISITPLAN;

CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT * FROM staging_routeplan