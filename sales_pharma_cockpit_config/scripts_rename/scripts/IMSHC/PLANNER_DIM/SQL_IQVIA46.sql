create or replace temporary view IQVIA46_planner_dim AS 
select 
  PLANNER_KEY,
  TENANT_ID,
  START_DATE,
  END_DATE,
  ACTIVITY_TYPE,
  ACTIVITY_DESCRIPTION,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_PLANNER_DIM
where PLANNER_KEY is not null

