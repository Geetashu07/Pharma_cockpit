--This deduplicate operation is used to remove duplicates that are a result of archiving the same data twice in one day
--where there are duplicates it will take the earlist archived version, making the etl process deterministic
CREATE OR REPLACE TEMP VIEW dedup_userterritory AS
SELECT 
HashKey, 
UserTerritorySrcId,
SalesRepSrcId,
SalesTerritorySrcId,
IsActive,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
DATE_ID,
Source_Filename
FROM
(
SELECT
--Create a hash key using all columns found in salesforce object (one hash key = one version of a record)
sha1(CONCAT_WS('_', Id, UserId, Territory2Id, IsActive)) AS hashKey, 
Id AS UserTerritorySrcId,
UserId AS SalesRepSrcId,
Territory2Id AS SalesTerritorySrcId, --IFCN_NA has seperate script because this column is different in global veeva
IsActive AS IsActive,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
DATE_ID,
Source_Filename,
row_number() over (partition by Id, DATE_ID order by date_inserted ASC ) as row_num
--land table is paramaterised so this etl process can be done with old incremetal arhive
--and new daily snapshort archive
FROM $land_table ) 

WHERE row_num=1