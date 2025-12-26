create or replace temporary view dedup_Group AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModStamp DESC) as ROWNUM,
CreatedById,
CreatedDate,
DeveloperName,
DoesIncludeBosses,
DoesSendEmailToMembers,
Email,
Id,
LastModifiedById,
LastModifiedDate,
Name,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey, 
OwnerId,
RelatedId,
SystemModstamp,
Type,
Source_Filename as SourceFile,
NULL as DQ,
NULL as DQR


FROM LAND_GroupSF
) as x 

WHERE ROWNUM =1 
