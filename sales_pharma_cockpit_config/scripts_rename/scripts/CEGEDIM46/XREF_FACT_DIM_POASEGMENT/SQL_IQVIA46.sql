create or replace temporary view iqvia46_XREF_FACT_DIM_POASEGMENT as
SELECT
XREF_FACT_DIM_KEY,
TENANT_ID,
CUSTOMER_ID,
ALIGNMENT_ID,
PERIOD_ID,
EXECUTION_STATUS,
Source_Filename,
--LEFT(RIGHT(source_filename,21),6) as month_id,
--LEFT(RIGHT(source_filename,21),8) as date_id,
--left(right(source_filename,21),14) as date_inserted
DATE_ID
FROM LAND_XREF_FACT_DIM_POASEGMENT