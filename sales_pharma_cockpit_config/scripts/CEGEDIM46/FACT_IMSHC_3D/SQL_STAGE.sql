create or replace temporary view staging_FACT_IMSHC_3D as 
select distinct
    concat('Cegedim_',FACT_3D_KEY) as 3DId,
    FACT_3D_KEY as 3DSrcId,
    ID_3D_KEY as DimSrcId,
    concat('Cegedim_',acc.Country,'_', EVENT_ID) as CallId,
    EVENT_ID as CallSrcId,
    FACT_3D_DATE_DT as ActivityDate,
    FACT_3D_DATE_KEY as ActivityDateKey,
    concat('Cegedim_',acc.Country,'_', CUSTOMER_KEY) as ExecAccountId,
    CUSTOMER_KEY as ExecAccountSrcId,
    coalesce(call.SalesRepId, 'Unknown') as SalesRepId,
    coalesce(call.SalesRepSrcId, 'Unknown') as SalesRepSrcId,
    concat('Cegedim_',acc.Country,'_', TERRITORY_KEY) as SalesTerritoryId,
    TERRITORY_KEY as SalesTerritorySrcId,
    concat_ws('_','Cegedim',acc.Country,PRODUCT_KEY) as ExecProductId,
    PRODUCT_KEY as ExecProductSrcId,
    concat('Cegedim_',acc.Country,'_', PERIOD_KEY) as CycleId,
    PERIOD_KEY as CycleSrcId,
    'Cegedim 46 File' as Source,
    SOURCEFILE as SourceFile,
    acc.Country,
    False as IsDeleted,
    null as CreatedDate,
    AUDIT_INSERT_TS as LastModifiedDate,
    current_timestamp() as ETLDate,
    MEASURE_NAME,
    MEASURE_VALUE
from dedup_FACT_IMSHC_3D fact

join (
	select ExecAccountSrcId, Country, Source,
    row_number() over (partition by ExecAccountSrcId order by startdate desc) as rn
	from $environment.sales_pharma_cockpit_gold.mart_account_2
	where source = 'Cegedim 46 File'
	) acc
on
	acc.Country in $countries 
    and CUSTOMER_KEY = acc.execaccountsrcid
    and acc.rn=1
left join (
    select 
        source, Country, CallSrcId, SalesRepId, SalesRepSrcId
        from $environment.sales_pharma_cockpit_gold.mart_callattendee
        where source = 'Cegedim 46 File'
    )call
on acc.Country = call.Country
and fact.EVENT_ID = call.CallSrcId
;
CACHE TABLE staging_FACT_IMSHC_3D
    