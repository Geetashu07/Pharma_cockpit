CREATE OR REPLACE TEMP VIEW stage_PARTNERPOS_TERRITORY_MASTER AS
SELECT 
    sha1(CONCAT_WS('_', CompanyCode, POSCode, /*TreeID,*/ NodeID, LevelNo)) AS hashKey,
    sha1(CONCAT_WS('_', CompanyCode, POSCode, /*TreeID,*/ NodeID, LevelNo)) AS semanticHashKey,
    CompanyCode AS Country,
    Source,
    CONCAT(Source, '_', CompanyCode, '_', POSCode,'_', NodeID) AS AccountTerritoryId,
    CONCAT(POSCode, '_', NodeId) AS AccountTerritorySrcId,
    CONCAT(Source, '_', CompanyCode, '_', NodeId) AS SalesTerritoryId,
    NodeId AS SalesTerritorySrcId,
    CONCAT(Source, '_', CompanyCode, '_', POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    REPLACE(LEFT(StartDate, 10), "-", "") AS StartDate,
    COALESCE(REPLACE(EndDate, "-", ""), date_id) AS EndDate,
    NULL AS DQ,
    NULL AS DQR,
    false AS isDeleted,
    1 AS IsActive,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    CURRENT_TIMESTAMP() AS CreatedDate,
    date_id,
    Source_Filename AS SourceFile
FROM dedup_PARTNERPOS_TERRITORY_MASTER;

CREATE OR REPLACE TEMP VIEW startEnd_PARTNERPOS_TERRITORY_MASTER AS
SELECT 
  HashKey,
  MIN(StartDate) AS StartDate,
  MAX(EndDate) AS EndDate
FROM stage_PARTNERPOS_TERRITORY_MASTER
GROUP BY hashKey;


CREATE OR REPLACE TEMP VIEW stage_PARTNERPOS_TERRITORY_MASTER_date_fix AS 
SELECT *
FROM (
SELECT *,
ROW_NUMBER() OVER (PARTITION BY hashKey ORDER BY EndDate desc) AS rn
FROM stage_PARTNERPOS_TERRITORY_MASTER)
where rn = 1;

CREATE OR REPLACE TEMP VIEW merge_final_account_territory AS 
SELECT
    a.AccountTerritoryId,
    a.AccountTerritorySrcId,
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.ExecAccountId,
    a.ExecAccountSrcId,
    a.Country,
    a.Source,
    t1.StartDate,
    t1.EndDate,
    t1.HashKey,
    t1.hashKey AS SemanticHashKey,
    a.SourceFile,
    a.date_id,
    a.ETLDate,
    a.CreatedDate,
    a.LastModifiedDate,
    a.IsDeleted,
    a.DQ,
    a.DQR
FROM startEnd_PARTNERPOS_TERRITORY_MASTER t1
LEFT JOIN stage_PARTNERPOS_TERRITORY_MASTER_date_fix a  
     ON t1.HashKey = a.HashKey  
     AND t1.EndDate >= a.date_id
WHERE a.country IN $countries;