create or replace temporary view staging_FACT_IMSHC_EVENT_DETAIL as select distinct
    concat('Cegedim_',EVENT_DETAIL_ID) as DetailingId,
    EVENT_DETAIL_ID as DetailingSrcId,
    concat('Cegedim_',EVENT_DETAIL_ID) as PresentationId,
    t3.CallAttendeeId,
    t3.CallAttendeeSrcId,
    EVENT_DETAIL_DATE_DT as ActivityDate,
    EVENT_DETAIL_DATE_KEY as ActivityDateKey,
    t3.ExecAccountId AS ExecPersonId,
    t3.ExecAccountSrcId AS ExecPersonSrcId,
    concat('Cegedim_',t3.Country,'_HC_PROD_',TENANT_KEY,'_',PRODUCT_KEY) as ExecProductId,
    t3.Country as Country,
	PRODUCT_KEY as ExecProductSrcId,
    t3.SalesRepId as SalesRepId,
    t3.SalesRepSrcId as SalesRepSrcId,
    concat('Cegedim_',t3.Country , '_', TERRITORY_KEY) as SalesTerritoryId,
    TERRITORY_KEY as SalesTerritorySrcId,
    'Cegedim 46 File' as Source,
    Source_Filename as SourceFile,
    False as IsDeleted,
    null as CreatedDate,
    AUDIT_INSERT_TS as LastModifiedDate,
    current_timestamp() as ETLDate,
    EVT_DTL_COUNT as DetailingCount,
    EVT_DTL_MIN * 60 as DetailingSeconds,
    null as CycleId,
    null as CycleSrcId,
    null as PeriodId,
    null as PeriodSrcId,    
    null as NumHCPDetailed,    
    null as DetailType_LOV,
    null as DetailType,
    null as DetailPriority_LOV,
    null as DetailPriority,
    null as IsParentCall,
    null as DetailWeighting,
    null as ExecProductGroupSrcId
from (    
  select 
  EVENT_DETAIL_ID, max(EVENT_DETAIL_KEY) EVENT_DETAIL_KEY, max(EVENT_DETAIL_DATE_KEY) EVENT_DETAIL_DATE_KEY, max(EVENT_ID) EVENT_ID, max(CUSTOMER_KEY) CUSTOMER_KEY, max(TERRITORY_KEY) TERRITORY_KEY, max(TENANT_KEY) TENANT_KEY,
  MAX(EVENT_DETAIL_DATE_DT) EVENT_DETAIL_DATE_DT, MAX(AUDIT_INSERT_TS) AUDIT_INSERT_TS, MAX(SOURCEFILE) Source_Filename, max(EVT_DTL_COUNT) EVT_DTL_COUNT, sum(EVT_DTL_MIN) EVT_DTL_MIN, max(PRODUCT_KEY) PRODUCT_KEY
  from (
    select EVENT_DETAIL_ID, EVENT_DETAIL_KEY, EVENT_DETAIL_DATE_KEY, EVENT_ID, CUSTOMER_KEY, TERRITORY_KEY, PERIOD_KEY, TENANT_KEY, EVENT_DETAIL_DATE_DT, AUDIT_INSERT_TS, SOURCEFILE, MEASURE_NAME, MEASURE_VALUE, PRODUCT_KEY from dedup_FACT_IMSHC_EVENT_DETAIL)
  pivot (sum(MEASURE_VALUE) s
  for MEASURE_NAME in ('EVT_DTL_COUNT','EVT_DTL_MIN'))
group by EVENT_DETAIL_ID) t1


left join (
	select Source,Country,CallAttendeeId,CallAttendeeSrcId,SalesRepId,SalesRepSrcId,CallDateKey, ExecAccountId, ExecAccountSrcId
	from $environment.sales_pharma_cockpit_gold.mart_CallAttendee
	where Source = 'Cegedim 46 File'
	) t3
on
	'Cegedim 46 File' = t3.Source and
	t1.EVENT_ID = t3.CallAttendeeSrcId