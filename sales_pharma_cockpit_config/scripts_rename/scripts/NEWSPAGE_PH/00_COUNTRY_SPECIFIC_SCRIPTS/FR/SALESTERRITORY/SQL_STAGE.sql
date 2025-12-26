CREATE OR REPLACE TEMP VIEW startEnd_V2 AS
SELECT 
  HashKey, 
  SalesTerritoryId,
  MIN(coalesce(date_format(cast(DateModification as timestamp),'yyyyMMdd'), date_id)) AS StartDate, 
  MAX(date_id) AS EndDate
FROM dedup_UNIVERSAL_Parent_Child_union
GROUP BY hashKey, SalesTerritoryId;

CREATE OR REPLACE TEMP VIEW startEnd_newEndDate AS
SELECT
  hashkey,
  SalesTerritoryId,  
  startDate,
  COALESCE(DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd'), EndDate) AS newEndDate,
  EndDate
FROM (
      SELECT 
        HashKey,
        startDate,
        EndDate,
        SalesTerritoryId,
        LAG(startDate, -1) OVER (PARTITION BY SalesTerritoryId ORDER BY startDate) AS nextStartDate --identify startdate of next record version        
      FROM startEnd_V2
);

CREATE OR REPLACE TEMPORARY VIEW merge_stage AS   
SELECT
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.ParentTerritoryId,
    a.ParentTerritorySrcId,
    a.date_id,
    a.Country,
    a.IsDeleted, 
    a.DateModification AS CreatedDate,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    a.TerritoryName,
    a.isParent,
    a.Source_Filename,
    a.DQ,
    a.DQR,
    '$source' AS Source,
    CURRENT_TIMESTAMP() AS ETLDate,
    t1.hashKey,
    t1.hashKey AS SemanticHashKey,
    t1.StartDate,
    t1.newEndDate as EndDate
FROM startEnd_newEndDate t1
LEFT JOIN dedup_UNIVERSAL_Parent_Child_union a  
    ON t1.HashKey = a.HashKey  
    AND t1.EndDate = a.DATE_ID
WHERE a.country IN $countries;