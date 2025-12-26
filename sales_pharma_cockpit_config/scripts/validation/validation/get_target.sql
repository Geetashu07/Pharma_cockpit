CREATE OR REPLACE TEMP VIEW target_data AS
SELECT DISTINCT $target_id AS id, country, source
FROM $schema.$target_table 
WHERE country in $countries and Source = '$source'