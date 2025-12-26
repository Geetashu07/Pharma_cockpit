create or replace temporary view IQVIA46_xfer_order AS 
select 
  XREF_FACT_DIM_KEY,
  TENANT_ID_FILE AS TENANT_ID,
  DATE_KEY,
  MEASURE_NAME,
  MEASURE_VALUE,
  OPERATION_FLAG,
  source_filename as SourceFile,
  --left(right(source_filename,21),6) as month_id,
  --left(right(source_filename,21),8) as date_id,
  DATE_ID
  --left(right(source_filename,21),14) as date_inserted
from land_XFER_ORDER
where XREF_FACT_DIM_KEY != 'XREF_FACT_DIM_KEY'

