create or replace temporary view staging as    
select   

concat('Veeva_IFCN_NA_',c.Country,'_', AccountTerritorySrcId) as AccountTerritoryId,
concat("Veeva_IFCN_NA_",c.Country,'_', SalesTerritorySrcId) as SalesTerritoryId,
concat("Veeva_IFCN_NA_",c.Country,'_', ExecAccountSrcId) AS ExecAccountId,
cast("Veeva_IFCN_NA" as STRING) as Source,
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
c.Country as Country,
Channel_LOV,
NULL AS Channel,
SourceFile,
DQ,
DQR
FROM dedup_AccountTerritory a Left Join  
( 

    Select * From
    (Select  SalesRepSrcId, Source, Country,row_number() OVER (PARTITION BY (SalesRepSrcId) ORDER BY ETLDate DESC) as ROWNUM 
        from $environment.sales_pharma_cockpit_gold.mart_Sales_Rep_History)  
        Where ROWNUM = 1) 
as c
on a.OwnerId =  c.SalesRepSrcId
Where c.Country in $countries