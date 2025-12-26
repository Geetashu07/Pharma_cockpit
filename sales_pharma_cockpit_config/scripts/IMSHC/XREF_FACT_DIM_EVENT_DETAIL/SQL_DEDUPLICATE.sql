CREATE OR REPLACE TEMPORARY VIEW DEDUP_XREF_FACT_DIM_EVENT_DETAIL AS
SELECT
    XREF_FACT_DIM_KEY,
    TENANT_ID,
    CUSTOMER_ID,
    EVENT_ID,
    EVENT_DETAIL_ID,
    SALESFORCE_ID,
    PRODUCT_ID,
    PERIOD_ID,
    SOURCEFILE,
    DATE_ID
FROM
(select 
    row_number() OVER (
        PARTITION BY (
            XREF_FACT_DIM_KEY,
            TENANT_ID,
            CUSTOMER_ID,
            EVENT_ID,
            EVENT_DETAIL_ID,
            SALESFORCE_ID,
            PRODUCT_ID,
            PERIOD_ID,
            DATE_ID) 
        ORDER BY (
            DATE_INSERTED
        ) DESC) as ROWNUM,
    XREF_FACT_DIM_KEY,
    TENANT_ID,
    CUSTOMER_ID,
    EVENT_ID,
    EVENT_DETAIL_ID,
    SALESFORCE_ID,
    PRODUCT_ID,
    PERIOD_ID,
    SOURCEFILE,
    DATE_ID
 FROM
IQVIA46_xref_fact_dim_event_detail) 
WHERE ROWNUM = 1

