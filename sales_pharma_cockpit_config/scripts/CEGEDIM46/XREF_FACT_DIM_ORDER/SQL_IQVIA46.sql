create or replace temporary view IQVIA46_xref_fact_dim_order AS 
select 
  XREF_FACT_DIM_KEY,
  TENANT_ID_FILE AS TENANT_ID,
  PRODUCT_ID,
  CUSTOMER_ID,
  EVENT_ID,
  SALESFORCE_ID,
  DISTRIBUTION_ID,
  INVOICE_NUMBER,
  ORDER_NUMBER,
  ORDER_DATE,
  INVOICE_DATE,
  ORDER_DELIVERY_ID,
  HEADER_STATUS,
  DELIVERY_STATUS,
  PERIOD_ID,
  ORDER_HEADER_ID,
  EXTERNAL_OH_ID_1,
  EXTERNAL_OD_ID_1,
  EXTERNAL_ORDER_NUMBER,
  ORDER_TYPE,
  EMPLOYEE_ID,
  source_filename as SourceFile,
  --left(right(source_filename,21),6) as month_id,
  --left(right(source_filename,21),8) as date_id,
  --left(right(source_filename,21),14) as date_inserted
  DATE_ID
from land_XREF_FACT_DIM_ORDER
where XREF_FACT_DIM_KEY != 'XREF_FACT_DIM_KEY'

