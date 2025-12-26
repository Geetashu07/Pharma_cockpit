create or replace temporary view IQVIA46_planner AS 
select 
  XREF_FACT_DIM_KEY,
  TENANT_ID,
  DATE_KEY,
  MEASURE_NAME,
  MEASURE_VALUE,
  OPERATION_FLAG,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_PLANNER
where XREF_FACT_DIM_KEY != 'XREF_FACT_DIM_KEY'

