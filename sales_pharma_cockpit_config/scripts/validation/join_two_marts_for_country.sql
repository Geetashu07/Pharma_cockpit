CREATE OR REPLACE TEMP VIEW dedup_get_country_from1 AS
SELECT *
FROM (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY ($mart_join_id1) ORDER BY $order_id1 DESC) AS ROWNUM
    FROM $schema.$get_country_from1
    )
WHERE ROWNUM = 1
;

CREATE OR REPLACE TEMP VIEW dedup_get_country_from2 AS
SELECT *
FROM (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY ($mart_join_id2) ORDER BY $order_id2 DESC) AS ROWNUM
    FROM $schema.$get_country_from2
    )
WHERE ROWNUM = 1
;


CREATE OR REPLACE TEMP VIEW compare_archive AS
SELECT DISTINCT t1.id, $country_value AS country,
True AS joinForCountry
FROM dedup_$land_table t1
LEFT JOIN dedup_get_country_from1 t2
ON $join_condition1
LEFT JOIN dedup_get_country_from2 t3
ON $join_condition2
WHERE $country_value in $countries;