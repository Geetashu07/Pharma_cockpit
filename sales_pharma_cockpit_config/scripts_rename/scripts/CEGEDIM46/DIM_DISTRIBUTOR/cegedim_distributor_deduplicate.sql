CREATE OR REPLACE temporary view dedup_distributor AS
SELECT * FROM (

SELECT
*,
row_number() OVER (PARTITION BY (DISTRIBUTOR_ID) ORDER BY date_id DESC) as ROWNUM
FROM LAND_Distributor
) as x

WHERE ROWNUM = 1