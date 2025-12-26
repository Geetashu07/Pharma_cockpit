create or replace temporary view staging_group as    
select   

RelatedId as  SalesTerritorySrcId,
cast("Veeva" as STRING) as Source,
current_timestamp as ETLDate,
Id,
CreatedById,
CreatedDate,
DeveloperName,
DoesIncludeBosses,
DoesSendEmailToMembers,
Email,
Name,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey, 
OwnerId,
RelatedId,
SystemModstamp,
Type,
SourceFile,
DQ,
DQR
FROM dedup_Group