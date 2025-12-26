CREATE OR REPLACE TEMP VIEW compare_archive AS
SELECT
id,
$archive_country AS country,
False AS joinForCountry
FROM dedup_$land_table
WHERE $archive_country in $countries