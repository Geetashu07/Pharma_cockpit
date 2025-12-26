CREATE OR REPLACE TEMP VIEW results AS
SELECT 
'$target_table' AS target,
t1.country,
'$source' AS source,
t1.joinForCountry,
COUNT(DISTINCT t1.id) AS archiveCount,
COUNT(DISTINCT t2.id) AS targetCount,
ROUND((COUNT(t2.id)*100)/COUNT(t1.id),2) AS percentThrough,
CURRENT_TIMESTAMP() AS testTime
FROM compare_archive t1
LEFT JOIN target_data t2
ON t1.id=t2.id
AND t1.country=t2.country
GROUP BY 
t1.country, 
t1.joinForCountry

;
INSERT INTO $schema.sales_pharma_cockpit_config.dataquality_VeevaArchiveToMartTestResults
SELECT * FROM results