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
cast('Veeva_IFCN_NA' as STRING) as Source


FROM dedup_recordtype
where rownum = 1
