CREATE OR REPLACE TEMP VIEW stage_GEOTREE AS
SELECT 
    sha1(CONCAT_WS('_', CompanyCode, /*TreeID,*/ NodeID, LevelNo, PNodeID, NodeDesc)) AS hashKey,
    sha1(CONCAT_WS('_', CompanyCode, /*TreeID,*/ NodeID, LevelNo, PNodeID, NodeDesc)) AS semanticHashKey,
    CompanyCode AS Country,
    Source,
    concat(Source, '_', CompanyCode, '_', NodeID) AS SalesTerritoryId,
    concat(Source, '_', CompanyCode, '_', PNodeID) AS ParentTerritoryId,
    NodeId AS SalesTerritorySrcId,
    NodeDesc AS TerritoryName,	
    REPLACE(LEFT(CreateDate, 10), "-", "") AS CreateDate,
    COALESCE(REPLACE(EndDate, "-", ""), date_id) AS EndDate,
    NodeDesc AS Description,
    if(PNodeId IS NULL, 0, 1) AS IsParent,
    PnodeId AS ParentTerritorySrcId,
    LevelNo AS GeotreeLevel,
    NULL AS DQ,
    NULL AS DQR,
    false AS isDeleted,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    date_id,
    Source_Filename
FROM dedup_GEOTREE;

CREATE OR REPLACE TEMP VIEW startEnd_GEOTREE AS
SELECT 
  HashKey,
  MIN(CreateDate) AS StartDate,
  MAX(EndDate) AS EndDate
FROM stage_GEOTREE
GROUP BY hashKey;

CREATE OR REPLACE TEMPORARY VIEW merge_stage AS   
SELECT
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.ParentTerritoryId,
    a.ParentTerritorySrcId,
    a.date_id,
    a.Country,
    a.IsDeleted, 
    a.LastModifiedDate,
    a.TerritoryName,
    a.isParent,
    a.GeotreeLevel,
    a.Source_Filename,
    a.DQ,
    a.DQR,
    a.Source,
    a.ETLDate,
    t1.hashKey,
    t1.hashKey AS SemanticHashKey,
    t1.StartDate,
    t1.EndDate
FROM startEnd_GEOTREE t1
LEFT JOIN (SELECT *,  ROW_NUMBER() OVER (PARTITION BY (HashKey) ORDER BY EndDate, date_id DESC) as ROWNUM FROM stage_GEOTREE) a  
    ON t1.HashKey = a.HashKey  
    AND t1.EndDate >= a.date_id
    AND a.ROWNUM = 1
WHERE a.country IN $countries;