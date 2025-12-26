CREATE OR REPLACE TEMP VIEW startEnd_V2 AS
SELECT 
  HashKey, 
  ExecAccountSrcId,
  MIN(coalesce(date_format(cast(DateModification as timestamp),'yyyyMMdd'), date_id)) AS StartDate, 
  MAX(date_id) AS EndDate
FROM dedup_UNIVERSAL_AccountTerritory
GROUP BY hashKey, ExecAccountSrcId;

CREATE OR REPLACE TEMP VIEW startEnd_newEndDate AS
SELECT
  hashkey,
  ExecAccountSrcId,  
  startDate,
  COALESCE(DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd'), EndDate) AS newEndDate,
  EndDate
FROM (
      SELECT 
        HashKey,
        startDate,
        EndDate,
        ExecAccountSrcId,
        LAG(startDate, -1) OVER (PARTITION BY ExecAccountSrcId ORDER BY startDate) AS nextStartDate --identify startdate of next record version        
      FROM startEnd_V2
);

CREATE OR REPLACE TEMPORARY VIEW merge_stage AS   
SELECT
    a.AccountTerritoryId,
    a.AccountTerritorySrcId,
    a.ExecAccountId,
    a.ExecAccountSrcId,
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.BrickId,
    a.BrickSrcId,
    a.date_id,
    a.Country,
    a.IsDeleted, 
    a.DateModification AS CreatedDate,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    a.BrickId,
    a.Name,
    a.SourceFile,
    a.DQ,
    a.DQR,
    '$source' AS Source,
    CURRENT_TIMESTAMP() AS ETLDate,
    t1.hashKey,
    t1.hashKey AS SemanticHashKey,
    t1.StartDate,
    t1.newEndDate as EndDate
FROM startEnd_newEndDate t1
LEFT JOIN dedup_UNIVERSAL_AccountTerritory a  
    ON t1.HashKey = a.HashKey  
    AND t1.EndDate = a.DATE_ID
WHERE a.country IN $countries;