create or replace temporary view IQVIA46_event_detail_dim AS 
select 
  XREF_FACT_DIM_KEY,
  TENANT_ID,
  PRESENTATION_NAME,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_EVENT_DETAIL_DIM
where XREF_FACT_DIM_KEY != 'XREF_FACT_DIM_KEY'
