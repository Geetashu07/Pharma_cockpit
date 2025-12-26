CREATE OR REPLACE TEMP VIEW stage_st AS
SELECT *,
    --dedup_salesterritory.Country,
    sha1(CONCAT_WS('_', SalesTerritorySrcId, TerritoryName, ParentTerritoryId, Description, ExternalId, TerritoryCycleTeam, LastModifiedDate)) AS hashKey,
    sha1(CONCAT_WS('_', SalesTerritorySrcId, TerritoryName, ParentTerritoryId, Description, TerritoryCycleTeam, ExternalId)) AS semanticHashKey
FROM dedup_salesterritory  ANTI JOIN $environment.sales_pharma_cockpit_gold.mart_deleted_salesterritory_2_deleted salesterritory_2_deleted--skip records that were manually deleted from source
ON dedup_salesterritory.salesTerritorySrcId = salesterritory_2_deleted.salesTerritorySrcId


;
--For each unique record (hash key) determine the  latest date the record can be found in archive (for end date)
--use the earliest lastmodified date for start date of record (earliest because sometimes a record has lastmodified
--date updated without any of the columns used to create hash key changing)

CREATE OR REPLACE TEMP VIEW startEnd AS
--Use earliest last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey, DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM stage_st
GROUP BY hashKey

;
CREATE OR REPLACE TEMP VIEW isParent AS
SELECT DISTINCT ParentTerritoryId AS ParentTerritorySrcId 
FROM stage_st
UNION 
(SELECT ParentTerritorySrcId  
FROM $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2 
WHERE source = '$source' and country in $countries)
;

--Join startEnd table to the last version of each record in dedup table (to create one record for each start/end combo)
--Make a join with sales_rep_histroy to identify territory country from salesrep id
CREATE OR REPLACE TEMP VIEW merge_final AS

SELECT 
CASE WHEN TerritoryName in ('ES','PT') THEN TerritoryName ELSE t2.Country END as Country,
concat_ws("_",'$source',t2.Country,t2.SalesTerritorySrcId) AS SalesTerritoryId,
t2.SalesTerritorySrcId,
TerritoryCycleTeam,
TerritoryName,
-- assign parent flag to  salesterritory id that is a parent territory 
CASE WHEN t4.ParentTerritorySrcId IS NULL OR TerritoryName in $countries THEN 0 ELSE 1 END AS IsParent,
CASE WHEN TerritoryName in ('ES','PT')  THEN NULL ELSE concat('$source',"_",t2.Country,"_",t2.ParentTerritoryId) END AS ParentTerritoryId,
CASE WHEN TerritoryName in ('ES','PT')  THEN NULL ELSE t2.ParentTerritoryId END AS ParentTerritorySrcId,
Description,
ExternalId,
StartDate,
EndDate,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
SourceFile,
t1.hashKey,
semanticHashKey,
CURRENT_TIMESTAMP() AS ETLDate,
'$source' AS source,
NULL AS DQ,
NULL AS DQR
FROM startEnd t1
LEFT JOIN stage_st t2
ON t1.HashKey = t2.HashKey
AND t1.EndDate = t2.DATE_ID
LEFT JOIN isParent t4
     ON t2.SalesTerritorySrcId = t4.ParentTerritorySrcId
WHERE t2.Country in $countries or TerritoryName in $countries