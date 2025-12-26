create or replace temporary view staging_recordtype as    
select   

Id ,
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
SystemModstamp,
cast("Veeva" as STRING) as Source


FROM dedup_recordtype
where rownum = 1
