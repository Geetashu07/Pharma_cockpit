CREATE OR REPLACE TEMPORARY VIEW staging_route AS    
SELECT 
  CONCAT('$source', '_', CompanyCode, '_', REPLACE(VisitCycleDesc, ' ', '_'), '_',SalesRepCode) AS RouteId, 
  CONCAT(VisitCycleDesc,'_', SalesRepCode) AS RouteSrcId, 
  VisitCycleDesc AS RouteName, 
  '$source' AS Source, 
  CompanyCode AS Country,
  CONCAT('$source', '_', CompanyCode, '_', SalesRepCode) AS SalesRepId, 
  SalesRepCode AS SalesRepSrcId, 
  NULL AS RouteType, 
  VisitCycleType AS RouteType_LOV, 
  NULL AS Channel, 
  'Pharmacy' AS Channel_LOV, 
  NULL As Status, 
  'Active' AS Status_LOV, 
  0 AS IsDeleted,  
  Source_Filename AS SourceFile,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
  CURRENT_TIMESTAMP() AS ETLDate,
  ROW_NUMBER() OVER (PARTITION BY (CompanyCode, VisitCycleDesc, SalesRepCode) ORDER BY date_id DESC) AS rownum
FROM dedup_RB01_VISITPLAN;


CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT * FROM staging_route WHERE rownum = 1


