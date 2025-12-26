create or replace temporary view IQVIA46_RATING_DIM AS 
select 
  CUSTOMER_ID,
  CODE_TYPE,
  CODE,
  REQUIRED_REPORTING,
  tenant_id,
  DESCRIPTION,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from LAND_DIM_IMSHC_CUSTOMER_RATING

