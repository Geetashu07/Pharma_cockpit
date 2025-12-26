create or replace temporary view staging as    
select   


concat('Veeva_',Country,'_', AccountTerritorySrcId) as AccountTerritoryId,
concat("Veeva_",Country,'_', SalesTerritorySrcId) as SalesTerritoryId,
concat("Veeva_",Country,'_', ExecAccountSrcId) AS ExecAccountId,
cast("Veeva" as STRING) as Source,
current_timestamp as ETLDate,
AccountTerritorySrcId,
OwnerId, 
IsDeleted, 
Name, 
CurrencyIsoCode, 
CreatedDate,
CreatedById, 
LastModifiedDate,
LastModifiedById,
SystemModStampKey,
MayEdit,
IsLocked,
LastViewedDate,
LastReferencedDate,
ExecAccountSrcId,
ExternalId1,
SalesTerritorySrcId,
MobileId,
TerritoryToAdd,
TerritoryToDrop,
Country,
Channel_LOV,
NULL AS Channel,
SourceFile,
DQ,
DQR
FROM dedup_AccountTerritory
where Country in $countries