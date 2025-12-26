--This deduplicate operation is used to remove duplicates that are a result of archiving the same data twice in one day
--where there are duplicates it will take the earlist archived version, making the etl process deterministic
CREATE OR REPLACE TEMP VIEW dedup_userterritory AS
SELECT 
HashKey, 
UserTerritorySrcId,
SalesRepSrcId,
SalesTerritorySrcId,
IsActive,
country,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
DATE_ID,
COALESCE(LastModifiedDate, current_timestamp()) AS StartDate,
Source_Filename
FROM
(
SELECT
--Create a hash key using all columns found in salesforce object (one hash key = one version of a record)
sha1(CONCAT_WS('_', TRIM(REPLACE(REPLACE(UPPER(UserTerritorySrcId),char(10),''),char(13),'')), TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')), TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')), IsActive)) AS hashKey, 
TRIM(REPLACE(REPLACE(UPPER(UserTerritorySrcId),char(10),''),char(13),'')) as UserTerritorySrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
CASE
    WHEN IsActive = '1' THEN true
    ELSE false
END AS IsActive,
country,
LastModifiedDate,
NULL as LastModifiedById,
NULL as SystemModstamp,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as DATE_ID,
StartDate,
Source_Filename,
ROW_NUMBER() OVER (PARTITION BY TRIM(REPLACE(REPLACE(UPPER(UserTerritorySrcId),char(10),''),char(13),'')),  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) 
                       ORDER BY  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) DESC) AS rowNum

FROM land_userterritory ) 

WHERE rowNum=1;