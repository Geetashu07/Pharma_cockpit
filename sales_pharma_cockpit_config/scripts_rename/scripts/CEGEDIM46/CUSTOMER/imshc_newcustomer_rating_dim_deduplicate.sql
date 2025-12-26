CREATE OR REPLACE TEMPORARY VIEW DEDUP_RATING_DIM AS
SELECT
    CUSTOMER_ID,
    CODE_TYPE,
    CODE,
    REQUIRED_REPORTING,
    tenant_id,
    DESCRIPTION,
    SOURCEFILE
FROM
(select 
    row_number() OVER (
        PARTITION BY (
            CUSTOMER_ID,
            CODE_TYPE,
            REQUIRED_REPORTING,
            tenant_id
            ) 
        ORDER BY (
            DATE_ID
        ) DESC) as ROWNUM,
    CUSTOMER_ID,
    CODE_TYPE,
    CODE,
    REQUIRED_REPORTING,
    tenant_id,
    DESCRIPTION,
    SOURCEFILE
 FROM
IQVIA46_RATING_DIM) 
WHERE ROWNUM = 1