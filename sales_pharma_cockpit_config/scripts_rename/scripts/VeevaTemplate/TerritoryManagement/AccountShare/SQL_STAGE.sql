CREATE OR REPLACE TEMP VIEW startEnd AS
--Use earliest last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey,SemanticHashKey, DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM dedup_AccountShare
GROUP BY hashKey, SemanticHashKey

;





create or replace temporary view merge_stage as   
select   
a.AccountTerritoryId,
SalesTerritoryId,
a.ExecAccountId,
a.ExecAccountSrcId,
'$source' AS Source,
CURRENT_TIMESTAMP() AS ETLDate,
a.AccountTerritorySrcId,
a.RowCause,
a.OwnerId as OwnerSrcId ,
concat('$source','_',a.Country,'_',a.OwnerId) as OwnerId,
a.IsDeleted, 
a.CreatedDate,
a.CreatedById, 
a.LastModifiedDate,
a.LastModifiedById,
SalesTerritorySrcId,
a.RBTarget,
a.Country,
a.SourceFile,
t1.hashKey,
t1.SemanticHashKey,
t1.StartDate,
t1.EndDate,
a.date_inserted,
a.DQ,
a.DQR
FROM StartEnd t1
LEFT JOIN dedup_AccountShare  a  
    ON t1.HashKey = a.HashKey  
    AND t1.EndDate = a.DATE_ID
where a.country in $countries

;

create or replace temporary view merge_final as 
SELECT *
FROM
--some attributes are being updated without updating last modified date, when this happens take most recently available record as truth
(SELECT *, ROW_NUMBER() OVER (PARTITION BY AccountTerritoryId,startDate ORDER BY LastModifiedDate DESC) AS RN
FROM merge_stage)
WHERE RN=1