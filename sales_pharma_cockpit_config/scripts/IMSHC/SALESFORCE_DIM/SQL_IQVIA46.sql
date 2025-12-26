create or replace temporary view IQVIA46_salesforce_dim AS 
select 
  SALESFORCE_ID,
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
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_SALESFORCE_DIM
where CAST(SALESFORCE_ID AS STRING) != 'SALESFORCE_ID'

