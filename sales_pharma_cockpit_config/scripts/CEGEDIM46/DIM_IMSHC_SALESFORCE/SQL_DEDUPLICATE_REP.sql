create or replace temporary view dedup_DIM_IMSHC_SALESFORCE AS 
select * from (
  select
      row_number() OVER (PARTITION BY (TERRITORY_KEY,DATE_ID) ORDER BY (SOURCEFILE) DESC ) as ROWNUM, 
      TERRITORY_KEY,
      LEFT(DATE_ID,6) MONTH_ID,
      DATE_ID,
      TENANT_ID, 
      TEAM_ID, 
      TEAM_NAME, 
      REGION_ID, 
      COUNTRY, 
      AREA, 
      AREA_EXTERNAL, 
      REGION, 
      REGION_EXTERNAL, 
      SUB_REGION, 
      SUB_REGION_EXTERNAL, 
      DISTRICT, 
      DISTRICT_EXTERNAL, 
      REP_TERRITORY, 
      REP_EXTERNAL, 
      ROLE, 
      STATUS, 
      AREA_MANAGER, 
      REGION_MANAGER, 
      SUB_REGION_MANAGER, 
      DISTRICT_MANAGER, 
      REP,
      SOURCEFILE
  from IMSHC_HIVE_SALESFORCE
  where TERRITORY_KEY is not null and date_id is not null
  ) x
where rownum = 1;