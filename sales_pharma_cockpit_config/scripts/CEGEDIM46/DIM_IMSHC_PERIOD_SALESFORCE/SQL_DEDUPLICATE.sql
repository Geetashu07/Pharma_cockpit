CREATE OR REPLACE TEMPORARY VIEW DEDUP_PERIOD_SALESFORCE_DIM AS
SELECT
    *
FROM
(select 
    row_number() OVER (
        PARTITION BY (
            SALESFORCE_ID,
            TENANT_ID,
            TEAM_ID,
            PERIOD_ID)
        ORDER BY (
            DATE_ID         
        ) DESC) as ROWNUM,
    *
 FROM
LAND_PERIOD_SALESFORCE_DIM ) 
WHERE ROWNUM = 1