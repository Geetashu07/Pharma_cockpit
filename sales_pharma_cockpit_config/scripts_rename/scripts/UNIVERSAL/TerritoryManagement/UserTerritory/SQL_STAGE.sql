--For each unique record (hash key) determine the  latest date the record can be found in archive (for end date)
--use lastmodified date for start date of record
CREATE OR REPLACE TEMP VIEW startEnd AS
--Use last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey,DATE_FORMAT(CAST(MIN(StartDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM dedup_userterritory 
GROUP BY hashKey

;
--Join startEnd table to the last version of each record in dedup table (to create one record for each start/end combo)
CREATE OR REPLACE TEMP VIEW merge_final AS
SELECT 
Country,
concat_ws("_",'$source',country,UserTerritorySrcId) AS UserTerritoryId,
UserTerritorySrcId,
concat_ws("_",'$source',country,t2.SalesRepSrcId) AS SalesRepId,
t2.SalesRepSrcId,
concat_ws("_",'$source',country,t2.SalesTerritorySrcId) AS SalesTerritoryId,
SalesTerritorySrcId,
IsActive,
t1.StartDate,
EndDate,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
Source_Filename,
t1.hashKey,
CURRENT_TIMESTAMP() AS ETLDate,
'$source' AS source,
NULL AS DQ,
NULL AS DQR
FROM startEnd t1
LEFT JOIN dedup_userterritory t2
ON t1.HashKey = t2.HashKey
AND t1.EndDate = t2.DATE_ID
WHERE country in $countries
