CREATE OR REPLACE TEMPORARY VIEW NEW_EVENT_DETAIL AS
SELECT
 XREF.XREF_FACT_DIM_KEY as EVENT_DETAIL_KEY 
,cast(FACT.DATE_KEY as int) as EVENT_DETAIL_DATE_KEY 
,CONCAT_WS('_', "HC_OTLT",FACT.TENANT_ID, XREF.CUSTOMER_ID) as CUSTOMER_KEY
,XREF.EVENT_ID
,XREF.EVENT_DETAIL_ID
,XREF.SALESFORCE_ID as TERRITORY_KEY
,XREF.PRODUCT_ID as PRODUCT_KEY
,XREF.PERIOD_ID PERIOD_KEY
,cast(Concat_ws('-',substr(FACT.DATE_KEY,1,4),substr(FACT.DATE_KEY,5,2),substr(FACT.DATE_KEY,7,2)) as date) as EVENT_DETAIL_DATE_DT
,cast(from_unixtime(unix_timestamp()) as timestamp) as AUDIT_INSERT_TS
,MEASURE_NAME
,cast(MEASURE_VALUE as decimal(18,4)) as MEASURE_VALUE
,cast(FACT.TENANT_ID as int)
,FACT.OPERATION_FLAG
,FACT.SOURCEFILE
,cast(SUBSTR(FACT.DATE_KEY, 1, 6) as int) as EVENT_DETAIL_MONTH_KEY
FROM dedup_xref_fact_dim_event_detail as XREF
JOIN dedup_event_detail as FACT
         ON XREF.XREF_FACT_DIM_KEY = FACT.XREF_FACT_DIM_KEY
         AND XREF.date_id = FACT.date_id
--          AND left(right(XREF.SourceFile,21),8) = left(right(FACT.SourceFile,21),8)

-- FROM imshc_landing.xref_fact_dim_event_detail XREF  JOIN imshc_landing.event_detail FACT
--           ON XREF.XREF_FACT_DIM_KEY = FACT.XREF_FACT_DIM_KEY
--           AND XREF.TENANT_ID = FACT.TENANT_ID