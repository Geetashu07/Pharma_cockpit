create or replace temporary view dedup_FACT_IMSHC_PLANNER AS 
select * from (
    SELECT
        row_number() OVER (PARTITION BY (PLANNER_KEY, TERRITORY_KEY, PLANNER_DATE_KEY, EMPLOYEE_ID) ORDER BY (AUDIT_INSERT_TS) DESC) as ROWNUM,
        PLANNER_DATE_KEY, 
        PLANNER_KEY, 
        TERRITORY_KEY, 
        EMPLOYEE_ID,
        PLANNER_DATE_DT, 
        AUDIT_INSERT_TS, 
        MEASURE_NAME, 
        MEASURE_VALUE, 
        PERIOD_KEY,
        SOURCEFILE,
        DATE_ID
    from IMSHC_HIVE_PLANNER
    where OPERATION_FLAG ='R'
    ) x
where rownum = 1