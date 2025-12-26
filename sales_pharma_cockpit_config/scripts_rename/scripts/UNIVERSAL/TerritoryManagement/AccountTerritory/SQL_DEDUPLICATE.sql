create or replace temporary view dedup_AccountShare
AS
Select 
sha1(CONCAT_WS('_', AccountTerritorySrcId,ExecAccountSrcId,OwnerId,SalesTerritorySrcId,IsDeleted,RowCause,UserOrGroupId,country, LastModifiedDate)) AS hashKey,
NULL AS SemanticHashKey,
concat('$source','_',country,'_', AccountTerritorySrcId) as AccountTerritoryId,
AccountTerritorySrcId,
date_id,
OwnerId, 
IsDeleted,
LastModifiedDate,
LastModifiedById,
SystemModStampKey, --date_format(cast(SystemModStamp as timestamp),'yyyyMMdd')
concat('$source','_',country,'_', ExecAccountSrcId) as ExecAccountId,
ExecAccountSrcId, --Account_vod__c
concat('$source','_',country,'_', SalesTerritorySrcId) as SalesTerritoryId,
SalesTerritorySrcId, --RelatedId
Type,
Country,
RowCause,
UserOrGroupId,
RBTarget,
SourceFile,
CreatedDate,
CreatedById,
date_inserted,
DQ,
DQR
 FROM 
(
SELECT 
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(AccountTerritorySrcId),char(10),''),char(13),'')), Country, coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8))) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(AccountTerritorySrcId),char(10),''),char(13),'')) as AccountTerritorySrcId, 
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_inserted,
NULL as OwnerId, 
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
NULL as Type,
country,
IsDeleted, 
LastModifiedDate,
LastModifiedById,
CreatedDate,
NULL as CreatedById,
NULL as SystemModStampKey, --date_format(cast(SystemModStamp as timestamp),'yyyyMMdd')
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId, --Account_vod__c
NULL as RowCause,
NULL as UserOrGroupId,
NULL AS RBTarget,
Source_Filename as SourceFile,
NULL as DQ,
NULL as DQR
FROM  LAND_AccountTerritory
)
WHERE rowNum =1;