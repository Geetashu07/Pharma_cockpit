create or replace temporary view FACT_IMSHC_PLANNER as
(
select distinct
    concat_ws('_','Cegedim',PLANNER_KEY) as TOTId,
    PLANNER_KEY as TOTSrcId,
    coalesce(TERRITORY_KEY,'Unknown') as SalesTerritorySrcId,
    concat_ws('_','Cegedim',nvl(trim(c.COUNTRY),'Unknown'),TERRITORY_KEY) as SalesTerritoryId,
    EMPLOYEE_ID as SalesRepSrcId,
    concat_ws('_','Cegedim',COALESCE(trim(c.COUNTRY),'Unknown'),EMPLOYEE_ID) as SalesRepId, 
    c.Country,
    'Cegedim 46 File' as Source,
    PLANNER_DATE_DT as TimeOffDate,
    PLANNER_DATE_KEY as TimeOffDateKey,
    SOURCEFILE as SourceFile,
    False as IsDeleted,
    null as CreatedDate,
    current_timestamp() as LastModifiedDate,
    current_timestamp() as ETLDate,
    concat('Cegedim_',PERIOD_KEY) as CycleId,
    PERIOD_KEY as CycleSrcId,
    null as TimeOffDesc,
    MEASURE_VALUE as TimeOffDuration,
    MEASURE_VALUE as HoursOff,
    null as Comment,
    DATE_ID
from dedup_Fact_imshc_planner p 
left join (select distinct SalesRepSrcId,  Country from $environment.sales_pharma_cockpit_gold.mart_SalesRepHistory_2 where country in $countries and Source = 'Cegedim 46 File') c 
    on p.EMPLOYEE_ID = c.SalesRepSrcId   

where MEASURE_NAME = 'ACTIVITY_DAYS'
);

create or replace temporary view  dedup_staging_FACT_IMSHC_PLANNER AS
SELECT 
	row_number() OVER (PARTITION BY (TOTId) ORDER BY (DATE_ID) DESC) as ROWNUM,	
	TOTId,
    TOTSrcId,
    SalesTerritorySrcId,
    SalesTerritoryId,
    SalesRepSrcId,
    SalesRepId, 
    Country,
    Source,
    TimeOffDate,
    TimeOffDateKey,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    CycleId,
    CycleSrcId,
    TimeOffDesc,
    TimeOffDuration,
    HoursOff,
    Comment
FROM 
	FACT_IMSHC_PLANNER;

create or replace temporary view staging_FACT_IMSHC_PLANNER AS 
SELECT 
    TOTId,
    TOTSrcId,
    SalesTerritorySrcId,
    SalesTerritoryId,
    SalesRepSrcId,
    SalesRepId, 
    Country,
    Source,
    TimeOffDate,
    TimeOffDateKey,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    CycleId,
    CycleSrcId,
    TimeOffDesc,
    TimeOffDuration,
    HoursOff,
    Comment
FROM    
    dedup_staging_FACT_IMSHC_PLANNER
WHERE ROWNUM = 1;


create or replace temporary view staging_FACT_IMSHC_PLANNER_deleted as 

select distinct PLANNER_KEY from (
select row_number() over (partition by PLANNER_KEY order by SOURCEFILE desc) rownum,* from IMSHC_HIVE_PLANNER
) where operation_flag='D' and rownum =1