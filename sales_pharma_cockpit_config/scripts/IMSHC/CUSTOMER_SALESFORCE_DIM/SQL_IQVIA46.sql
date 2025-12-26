create or replace temporary view IQVIA46_customer_salesforce_dim AS 
select 
  CUSTOMER_ID,
  SALESFORCE_ID,
  TENANT_ID,
  START_DATE,
  END_DATE,
  INTARGET_FLAG,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_customer_salesforce_dim
where CUSTOMER_ID != 'CUSTOMER_ID'
