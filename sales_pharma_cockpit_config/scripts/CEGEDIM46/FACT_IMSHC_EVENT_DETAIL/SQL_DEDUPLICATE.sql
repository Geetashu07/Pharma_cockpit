create or replace temporary view dedup_FACT_IMSHC_EVENT_DETAIL AS SELECT * from
	(select
		row_number() OVER (PARTITION BY (EVENT_DETAIL_ID,MEASURE_NAME) ORDER BY (EVENT_DETAIL_DATE_DT,REGEXP_EXTRACT(SOURCEFILE, '_(\\d{14})', 1)) DESC) as ROWNUM,
		EVENT_DETAIL_KEY, 
		EVENT_DETAIL_DATE_KEY,
        right(left(CUSTOMER_KEY,14),6) as TENANT_KEY,
		CUSTOMER_KEY,
		EVENT_ID,
		EVENT_DETAIL_ID,
		TERRITORY_KEY,
		PRODUCT_KEY,
		PERIOD_KEY,
		EVENT_DETAIL_DATE_DT,
		AUDIT_INSERT_TS,
		MEASURE_NAME,
		MEASURE_VALUE,
		SOURCEFILE
	from NEW_EVENT_DETAIL) as x
	where rownum = 1
    and EVENT_ID is not null
    --and PRODUCT_KEY is not null --commented as in Russia we get good records without product_key in them. Jessica clarified that attaching a product to detailing is optional.
	
    