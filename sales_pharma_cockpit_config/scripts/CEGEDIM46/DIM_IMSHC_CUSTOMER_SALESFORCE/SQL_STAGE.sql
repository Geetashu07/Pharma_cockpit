create or replace temporary view staging as    
select   
concat(source_short, '_', COALESCE(ac.Country, per.country),'_', t.CUSTOMER_KEY,'_',t.TERRITORY_KEY) as AccountTerritoryId,
concat(source_short, '_', COALESCE(ac.Country, per.country),'_', TERRITORY_KEY) as SalesTerritoryId,
concat(source_short, '_', COALESCE(ac.Country, per.country),'_', t.CUSTOMER_KEY) AS ExecAccountId, 
t.Source,
current_timestamp as ETLDate,
concat(t.CUSTOMER_KEY,'_',t.TERRITORY_KEY) as AccountTerritorySrcId,
null as OwnerId, 
false as IsDeleted, 
concat(COALESCE(ac.Country, per.country), '_', TERRITORY_KEY) as Name,
START_DATE as ResponsibilityStartDate, 
END_DATE as ResponsibilityEndDate,  
case when END_DATE is null then 1 else 0 end as isLatest,
null as CurrencyIsoCode, 
null as CreatedDate,
null as CreatedById, 
null as LastModifiedDate,
null as LastModifiedById,
SNAPSHOT_DATE as SystemModStampKey,
null as MayEdit,
null as IsLocked,
null as LastViewedDate,
null as LastReferencedDate,
t.CUSTOMER_KEY as ExecAccountSrcId, 
null as ExternalId1,
TERRITORY_KEY as SalesTerritorySrcId,
null as MobileId,
null as TerritoryToAdd,
null as TerritoryToDrop,
COALESCE(ac.Country, per.country) as Country, 
null as Channel_LOV,
NULL AS Channel,
t.SOURCEFILE as SourceFile,
null DQ,
null as DQR
FROM dedup_DIM_IMSHC_CUSTOMER_SALESFORCE as t
left join (SELECT DISTINCT ExecAccountSrcId, country 
        FROM $environment.sales_pharma_cockpit_gold.mart_accounthistory_2 
        WHERE source = '$source'
        AND country in $countries)
        as ac
on ac.ExecAccountSrcId = t.CUSTOMER_KEY
left join (SELECT DISTINCT personSrcId, country 
        FROM $environment.sales_pharma_cockpit_gold.mart_personhistory 
        WHERE source = '$source'
        AND country in $countries)
        as per
on per.personSrcId = t.CUSTOMER_KEY
WHERE COALESCE(ac.Country, per.country) IN $countries

