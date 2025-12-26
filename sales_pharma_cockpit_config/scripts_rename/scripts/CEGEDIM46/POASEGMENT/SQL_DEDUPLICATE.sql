create or replace temporary view dedup_POASEGMENT AS 

SELECT
    XREF_FACT_DIM_KEY,
    tenant_id,
    DATE_KEY,
    MEASURE_NAME,
    MEASURE_VALUE,
    OPERATION_FLAG,
    Source_Filename
FROM (
        SELECT
            row_number() OVER (PARTITION BY (XREF_FACT_DIM_KEY) ORDER BY (DATE_ID) DESC) as ROWNUM,
            XREF_FACT_DIM_KEY,
            tenant_id,
            DATE_KEY,
            MEASURE_NAME,
            MEASURE_VALUE,
            OPERATION_FLAG,
            Source_Filename
        
        from iqvia46_POASEGMENT
)
WHERE ROWNUM=1
;
CACHE TABLE dedup_POASEGMENT