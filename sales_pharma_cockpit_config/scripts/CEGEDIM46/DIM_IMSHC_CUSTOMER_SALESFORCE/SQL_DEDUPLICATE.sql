create or replace temporary view dedup_DIM_IMSHC_CUSTOMER_SALESFORCE AS
select distinct * FROM
(
SELECT
    row_number() OVER (PARTITION BY (
            CUSTOMER_KEY,
            TERRITORY_KEY,
            TENANT_ID,
            START_DATE
        ) ORDER BY 
            SNAPSHOT_DATE
        DESC, END_DATE DESC) as ROWNUM,
    CUSTOMER_KEY,
    TERRITORY_KEY,
    TENANT_ID,
    SNAPSHOT_DATE,
    START_DATE,
    END_DATE,
    INTARGET_FLAG,
    SOURCEFILE,
    '$source' AS source,
    CASE WHEN '$source' = 'Cegedim 46 File' THEN 'Cegedim' ELSE '$source' END AS source_short
FROM IMSHC_HIVE_CUSTOMER_SALESFORCE_DIM
) 

where ROWNUM = 1

