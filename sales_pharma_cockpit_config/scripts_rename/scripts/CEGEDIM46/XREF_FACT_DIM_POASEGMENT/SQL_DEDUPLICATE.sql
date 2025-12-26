create or replace temporary view dedup_XREF_FACT_DIM_POASEGMENT  AS 

SELECT
   XREF_FACT_DIM_KEY,
    CUSTOMER_ID,
    ALIGNMENT_ID,
    PERIOD_ID,
    EXECUTION_STATUS,
    Source_Filename,
    --date_inserted,
    tenant_id,
    --month_id,
    date_id
FROM (
        SELECT
            row_number() OVER (PARTITION BY (XREF_FACT_DIM_KEY) ORDER BY (DATE_ID) DESC) as ROWNUM,
           XREF_FACT_DIM_KEY,
            CUSTOMER_ID,
            ALIGNMENT_ID,
            PERIOD_ID,
            EXECUTION_STATUS,
            Source_Filename,            
            --date_inserted,
            tenant_id,
            --month_id,
            date_id
        
        from iqvia46_XREF_FACT_DIM_POASEGMENT
)
WHERE ROWNUM=1

;
CACHE TABLE dedup_XREF_FACT_DIM_POASEGMENT