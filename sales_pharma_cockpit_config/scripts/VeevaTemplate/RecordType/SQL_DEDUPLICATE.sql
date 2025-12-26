create or replace temporary view dedup_recordtype AS
SELECT * FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC,date_inserted DESC, date_id DESC) as ROWNUM,
Id,
Name,
DeveloperName,
NamespacePrefix,
Description,
BusinessProcessId,
SobjectType,
IsActive,
IsPersonType,
CreatedById,
CreatedDate,
LastModifiedById,
LastModifiedDate,
SystemModstamp

	
FROM LAND_RECORDTYPE ) as x
WHERE ROWNUM = 1