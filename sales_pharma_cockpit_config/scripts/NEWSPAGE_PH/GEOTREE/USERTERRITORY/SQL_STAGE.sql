CREATE OR REPLACE TEMP VIEW stage_SALESMAN_TERRITORY_MASTER AS
SELECT 
    sha1(CONCAT_WS('_', CompanyCode, SalesRepCode, NodeID, LevelNo, NodeDesc, coalesce(Txt1, NodeID))) AS hashKey,
    sha1(CONCAT_WS('_', CompanyCode, SalesRepCode, NodeID, LevelNo, NodeDesc, coalesce(Txt1, NodeID))) AS semanticHashKey,
    CompanyCode AS Country,
    Source,
    CONCAT(Source, '_', CompanyCode, '_', SalesRepCode,'_', coalesce(Txt1, NodeID)) AS UserTerritoryId,
    CONCAT(SalesRepCode, '_', coalesce(Txt1, NodeID)) AS UserTerritorySrcId,
    CONCAT(Source, '_', CompanyCode, '_', SalesRepCode) AS SalesRepId,
    SalesRepCode AS SalesRepSrcId,
    CONCAT(Source, '_', CompanyCode, '_', coalesce(Txt1, NodeID)) AS SalesTerritoryId,
    coalesce(Txt1, NodeID) AS SalesTerritorySrcId,
    PositionCode,
    PositionDesc as PositionDescription,
    PositionType,
    REPLACE(LEFT(StartDate, 10), "-", "") AS StartDate,
    COALESCE(REPLACE(EndDate, "-", ""), date_id) AS EndDate,
    NULL AS DQ,
    NULL AS DQR,
    false AS isDeleted,
    1 AS IsActive,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    date_id,
	Source_Filename
FROM dedup_SALESMAN_TERRITORY_MASTER
WHERE SalesRepCode IS NOT NULL;

CREATE OR REPLACE TEMP VIEW startEnd_SALESMAN_TERRITORY_MASTER AS
SELECT 
  HashKey,
  MIN(StartDate) AS StartDate,
  MAX(EndDate) AS EndDate
FROM stage_SALESMAN_TERRITORY_MASTER
GROUP BY hashKey;

CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT 
  t2.UserTerritoryId,
  t2.UserTerritorySrcId,
  t2.SalesRepId,
  t2.SalesRepSrcId,
  t2.SalesTerritoryId,
  t2.SalesTerritorySrcId,
  t2.PositionCode,
  t2.PositionDescription,
  t2.PositionType,
  t2.IsActive,
  t1.StartDate,
  t1.EndDate,
  t2.LastModifiedDate,
  t2.ETLDate,
  t2.date_id,
  t2.Country,
  t2.Source,
  t2.Source_Filename,
  t1.HashKey,
  t1.hashKey AS SemanticHashKey,
  NULL AS DQ,
  NULL AS DQR
FROM startEnd_SALESMAN_TERRITORY_MASTER t1
LEFT JOIN stage_SALESMAN_TERRITORY_MASTER t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate >= t2.date_id
WHERE country IN $countries;