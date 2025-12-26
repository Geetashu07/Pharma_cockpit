create or replace temporary view iqvia46_POASEGMENT as
SELECT
XREF_FACT_DIM_KEY,
TENANT_ID,
DATE_KEY,
MEASURE_NAME,
MEASURE_VALUE,
OPERATION_FLAG,
Source_Filename,
--LEFT(RIGHT(source_filename,21),6) as month_id,
--LEFT(RIGHT(source_filename,21),8) as date_id,
--left(right(source_filename,21),14) as date_inserted
DATE_ID
FROM LAND_POASEGMENT