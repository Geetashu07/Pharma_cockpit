CREATE OR REPLACE TEMP VIEW dedup_$land_table AS
SELECT *
FROM (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY (id) ORDER BY LastModifiedDate DESC) AS ROWNUM
    FROM $land_table 
    )
WHERE ROWNUM = 1
AND isDeleted = False