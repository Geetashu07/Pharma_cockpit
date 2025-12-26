create or replace temporary view IQVIA46_product_dim AS 
select 
  PRODUCT_ID,
  TENANT_ID,
  PRODUCT_SKU,
  BRAND,
  CATEGORY,
  L4,
  L5,
  PRODUCT_TYPE,
  IMS_PRODUCT_ID,
  STATUS,
  REGION_ID,
  EAN_CODE,
  DESCRIPTION_TEXT,
  PARENT_PRODUCT_ID,
  PARENT_PRODUCT_NAME,
  PARENT_EAN_CODE,
  PARENT_DESCRIPTION_TEXT,
  PARENT_PRODUCT_TYPE,
  MSL_PRIORITY,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_PRODUCT_DIM
where PRODUCT_ID != 'PRODUCT_ID'

