CREATE OR REPLACE TEMP VIEW dedup_$get_country_from AS
SELECT *
FROM (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY (id) ORDER BY LastModifiedDate DESC) AS ROWNUM
    FROM $get_country_from 
    )
WHERE ROWNUM = 1
AND isDeleted = False

;


CREATE OR REPLACE TEMP VIEW compare_archive AS
SELECT DISTINCT t1.id, t2.$archive_country AS country,
True AS joinForCountry
FROM dedup_$land_table t1
LEFT JOIN dedup_$get_country_from t2
ON $join_condition
WHERE t2.$archive_country in $countries