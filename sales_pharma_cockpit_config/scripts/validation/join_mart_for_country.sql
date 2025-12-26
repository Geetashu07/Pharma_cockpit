CREATE OR REPLACE TEMP VIEW dedup_$get_country_from AS
SELECT *
FROM (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY ($mart_join_id) ORDER BY ETLDATE DESC) AS ROWNUM
    FROM $schema.mart_$get_country_from 
    )
WHERE ROWNUM = 1

;


CREATE OR REPLACE TEMP VIEW compare_archive AS
SELECT DISTINCT t1.id, t2.country AS country,
True AS joinForCountry
FROM dedup_$land_table t1
LEFT JOIN dedup_$get_country_from t2
ON $join_condition
WHERE t2.country in $countries