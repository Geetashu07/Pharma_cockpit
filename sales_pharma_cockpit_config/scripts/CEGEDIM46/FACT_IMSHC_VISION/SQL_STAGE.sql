create or replace temporary view staging_FACT_IMSHC_VISION_x as select distinct
    concat('Cegedim_',acc.country,'_', VISION_KEY) as AuditId,
    VISION_KEY as AuditSrcId,
    concat('Cegedim_',acc.country,'_', SURVEY_KEY) as ScorecardId,
    SURVEY_KEY as ScorecardSrcId,
    concat('Cegedim_',acc.country,'_', SURVEY_QUESTION_KEY) as ResponseId,
    SURVEY_QUESTION_KEY as ResponseSrcId,
    VISION_DATE_DT as AuditDate,
    VISION_DATE_KEY as AuditDateKey,
    concat('Cegedim_', acc.country,'_', EVENT_ID) as CallId,
    EVENT_ID as CallSrcId,
    acc.ExecAccountId as ExecAccountId,
    CUSTOMER_KEY as ExecAccountSrcId,
    -- concat('Cegedim_',TERRITORY_KEY) as SalesTerritoryId,
    -- concat_ws('_','Cegedim',nvl(trim(COUNTRY),'Unknown'),nvl(TERRITORY_KEY,'Unknown')) as SalesTerritoryId,    
    TERRITORY_KEY as SalesTerritorySrcId,
    concat('Cegedim_', acc.country,'_', PERIOD_KEY) as CycleId,
    PERIOD_KEY as CycleSrcId,
    'Cegedim 46 File' as Source,
    Source_Filename as SourceFile,
    False as IsDeleted,
    null as CreatedDate,
    AUDIT_INSERT_TS as LastModifiedDate,
    current_timestamp() as ETLDate,
    VISION_SCORE as VisionScore,
    VISION_WEIGHT as VisionWeight,
    VISION_REP_CHECK as VisionRepCheck,
    MSL_VISION_FULLY_STOCKED as MSLInStock
from (    
  select 
  VISION_KEY, SURVEY_KEY, SURVEY_QUESTION_KEY, EVENT_ID, 
  max(CUSTOMER_KEY) as CUSTOMER_KEY, max(TERRITORY_KEY) as TERRITORY_KEY, 
  max(VISION_DATE_KEY) VISION_DATE_KEY, MAX(PERIOD_KEY) PERIOD_KEY, 
  MAX(VISION_DATE_DT) VISION_DATE_DT, MAX(AUDIT_INSERT_TS) AUDIT_INSERT_TS,
  MAX(SOURCEFILE) Source_Filename, max(VISION_SCORE) VISION_SCORE, 
  max(VISION_REP_CHECK) VISION_REP_CHECK, max(VISION_WEIGHT) VISION_WEIGHT,
  MAX(MSL_VISION_FULLY_STOCKED) MSL_VISION_FULLY_STOCKED
  from (
    select 
      VISION_DATE_KEY, 
      VISION_KEY, 
      EVENT_ID, 
      CUSTOMER_KEY, 
      TERRITORY_KEY, 
      PERIOD_KEY, 
      SURVEY_KEY, 
      SURVEY_QUESTION_KEY, 
      VISION_RESPONSE, 
      VISION_DATE_DT, 
      AUDIT_INSERT_TS, 
      SOURCEFILE, 
      MEASURE_NAME, 
      MEASURE_VALUE 
    from dedup_FACT_IMSHC_VISION 
    where rownum =1 and MEASURE_NAME in ('VISION_SCORE','VISION_REP_CHECK','VISION_WEIGHT','MSL_VISION_FULLY_STOCKED') 
      and LENGTH(SURVEY_QUESTION_KEY) > 20)
  pivot (sum(MEASURE_VALUE) s
  for MEASURE_NAME in ('VISION_SCORE','VISION_REP_CHECK','VISION_WEIGHT','MSL_VISION_FULLY_STOCKED'))
group by VISION_KEY, SURVEY_KEY, SURVEY_QUESTION_KEY, EVENT_ID) f
join (
    select Source, ExecAccountId, ExecAccountSrcId, country,
    row_number() over (partition by ExecAccountSrcId order by (startdate, sourcefile) desc) as row_n from $environment.sales_pharma_cockpit_gold.mart_account_2 where sourcefile is not null
    ) acc on 'Cegedim 46 File' = acc.Source and f.CUSTOMER_KEY = acc.ExecAccountSrcId and acc.row_n=1


    	