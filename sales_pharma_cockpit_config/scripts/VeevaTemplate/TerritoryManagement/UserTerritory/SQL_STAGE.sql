
--For each unique record (hash key) determine the  latest date the record can be found in archive (for end date)
--use lastmodified date for start date of record
CREATE OR REPLACE TEMP VIEW startEnd AS
--Use last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey,DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM dedup_userterritory 
GROUP BY hashKey

;
--Join startEnd table to the last version of each record in dedup table (to create one record for each start/end combo)
--Make a join with sales_rep_histroy to identify territory country from salesrep id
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
StartDate,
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
LEFT JOIN (
    
    SELECT country,salesrepsrcid FROM (
                        SELECT  country,salesrepsrcid, row_number() OVER (PARTITION BY (salesrepsrcid) ORDER BY LastModifiedDate DESC ) AS ROWNUM 
                        FROM $environment.sales_pharma_cockpit_gold.mart_SalesRepHistory_2 
                        WHERE SOURCE = '$source' and country in $countries  
                   )  
                   WHERE ROWNUM = 1 
    ) t3
ON t2.salesrepsrcid=t3.salesrepsrcid
WHERE country in $countries

