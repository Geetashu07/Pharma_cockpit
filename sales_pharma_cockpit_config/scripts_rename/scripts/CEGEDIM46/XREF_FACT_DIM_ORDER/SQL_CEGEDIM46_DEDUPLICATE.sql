create or replace temporary view dedup_FACT_IMSHC_ORDER AS
select * from (
    select
        row_number() OVER (PARTITION BY (ORDER_HEADER_ID, ORDER_DELIVERY_ID, PRODUCT_KEY, MEASURE_NAME) ORDER BY left(right(Source_Filename_OrderItem,21),14)  DESC) as ROWNUM,
        ORDER_DLVRY_DATE_KEY,
        CUSTOMER_KEY,
        PRODUCT_KEY,
        EVENT_ID,
        TERRITORY_KEY,
        DISTRIBUTOR_KEY,
        INVOICE_NUMBER,
        ORDER_NUMBER,
        ORDER_DATE_KEY,
        INVOICE_DATE_KEY,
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
        ORDER_DATE_DT,
        AUDIT_INSERT_TS,
        MEASURE_NAME,
        MEASURE_VALUE,
        ORDER_DLVRY_MONTH_KEY,
        IsDeleted,
        Source_Filename_OrderItem,
        Source_Filename_Order

from FACT_IMSHC_ORDER
    ) 
where rownum = 1;