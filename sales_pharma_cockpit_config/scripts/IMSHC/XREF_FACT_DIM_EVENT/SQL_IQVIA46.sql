create or replace temporary view IQVIA46_xref_fact_dim_event AS 
select 
  XREF_FACT_DIM_KEY,
  TENANT_ID,
  SALESFORCE_ID,
  CUSTOMER_ID,
  EVENT_ID,
  PERIOD_ID,
  CLM_ID,
  EMPLOYEE_ID,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_XREF_FACT_DIM_EVENT
where XREF_FACT_DIM_KEY != 'XREF_FACT_DIM_KEY'

