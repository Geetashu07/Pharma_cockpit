create or replace temporary view staging_FACT_IMSHC_EVENT as 
(
select 
    concat_ws('_','Cegedim',t2.Country,TERRITORY_KEY) as UserTerritoryId,
    concat_ws('_','Cegedim',t2.Country,EmployeeSrcId) as SalesRepId,
     -- this is salesforce_id at raw!
    EmployeeSrcId as SalesRepSrcId,
    null as SalesTeamName,
    concat('Cegedim_',t2.Country,'_',CycleSrcId) as CycleId,
    concat_ws('_','Cegedim',t2.Country,TERRITORY_KEY) as SalesTerritoryId,
    TERRITORY_KEY as SalesTerritorySrcId,
    concat('Cegedim_',t2.Country,'_',t1.ExecAccountSrcId) as ExecAccountId,
    concat('Cegedim_',t2.Country,'_',EVENT_ID) as CallId,
    t4.EVENT_DATE_DT as CallDate,
    t4.EVENT_DATE_KEY as CallDateKey,
   t2.Country as Country,
    t1.*
from (
    select distinct

        EVENT_ID as CallSrcId,
        -- EVENT_DATE_DT as CallDate,
        -- EVENT_DATE_KEY as CallDateKey,
        --concat('Cegedim_',CUSTOMER_KEY) as ExecAccountId,
        CUSTOMER_KEY as ExecAccountSrcId,
        cast(null as STRING) as RouteId,
        null as RouteSrcId,
        'Cegedim 46 File' as Source,
        SOURCEFILE as SourceFile,
        False as IsDeleted,
        cast(null as STRING) as CreatedDate,
        AUDIT_INSERT_TS as LastModifiedDate,
        current_timestamp() as ETLDate,
        PERIOD_KEY as CycleSrcId,
        CAST(EVT_CALL_DURATION_MIN AS DECIMAL(18,4)) as CallDuration,
        CASE WHEN EVT_COUNT > 0 THEN True ELSE False END AS IsDetailed,
        cast(null as STRING) as DetailingSeconds,
        null as DetailingType,
        null as DetailingType_LOV,
        null as ParentCallId,
        null as NumProductDetailed,
        null as IsBlitzCall,
        null as DaysToClose,
        null as IsHCPCall,
        true as IsParentCall,
        null as NextCallObjectives,
        null as Latitude,
        null as Longitude,
        null as IsKeyMessage,
        null as IsCLM_LOV,
        null as IsCLM,
        null as IsCLMDetail,
        null as IsSampled,
        null as NumAttendees,
        null as AttendeeType,
        null as Address,
        null as RecordTypeId,
        null as DetailedProducts,
        -- concat_ws('_','Cegedim',TERRITORY_KEY,LEFT(EVENT_DATE_KEY,6)) as SalesTerritorySnapshotId,
        -- 'Cegedim_'||TERRITORY_KEY as SalesTerritoryId,
        TERRITORY_KEY,
        EMPLOYEE_ID as EmployeeSrcId,
        null as OriginalParentCallId
    from (    
        select max(EVENT_DATE_KEY) EVENT_DATE_KEY, EVENT_ID, max(CUSTOMER_KEY) CUSTOMER_KEY, max(TERRITORY_KEY) TERRITORY_KEY, MAX(PERIOD_KEY) PERIOD_KEY, MAX(EVENT_DATE_DT) EVENT_DATE_DT, MAX(AUDIT_INSERT_TS) AUDIT_INSERT_TS, MAX(SOURCEFILE) SOURCEFILE, max(EVT_CALL_DURATION_MIN) EVT_CALL_DURATION_MIN, max(EVT_COUNT) EVT_COUNT, max(EVT_DETAILED_MIN) EVT_DETAILED_MIN, max(EVT_DETAILED_IND) EVT_DETAILED_IND, max(EMPLOYEE_ID) as EMPLOYEE_ID
        from (
            select 
                EVENT_DATE_KEY, EVENT_ID, CUSTOMER_KEY, EVENT_KEY, TERRITORY_KEY, PERIOD_KEY, EVENT_DATE_DT, AUDIT_INSERT_TS, SOURCEFILE, EMPLOYEE_ID, MEASURE_NAME, MEASURE_VALUE
            from dedup_FACT_IMSHC_EVENT 
            where MEASURE_NAME in ('EVT_CALL_DURATION_MIN','EVT_COUNT','EVT_DETAILED_MIN','EVT_DETAILED_IND')
            )
        pivot (
            sum(MEASURE_VALUE) s
            for MEASURE_NAME in ('EVT_CALL_DURATION_MIN','EVT_COUNT','EVT_DETAILED_MIN','EVT_DETAILED_IND')
            )
        group by EVENT_ID)
	) t1

left join
        (SELECT salesrepid, salesrepsrcid, country 
        from $environment.sales_pharma_cockpit_gold.mart_salesrep_2 
        where isLatest=1
        and source ='Cegedim 46 File' 
        and country in $countries) t2
    on t1.EmployeeSrcId = t2.salesrepsrcid

  left join (
SELECT  EVENT_ID,
	    EVENT_DATE_KEY,
	    EVENT_DATE_DT
        from (
	        select row_number() OVER (PARTITION BY (EVENT_ID) ORDER BY (AUDIT_INSERT_TS) DESC) as ROWNUM,
            EVENT_ID,
            EVENT_DATE_KEY,
            EVENT_DATE_DT
    from NEW_EVENT
    where operation_flag='R'
)
where ROWNUM =1


    ) t4
on
    t1.CallSrcId = t4.event_id

)

;

create or replace temporary view staging_FACT_IMSHC_EVENT_deleted as 

select distinct event_id from (
select row_number() over (partition by event_id order by audit_insert_ts desc) rownum,* from NEW_EVENT where operation_flag='D'
) where rownum =1
