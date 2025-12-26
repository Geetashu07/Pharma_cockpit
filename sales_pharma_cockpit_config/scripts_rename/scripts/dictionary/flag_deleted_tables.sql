
--identify deleted values using anti join
CREATE OR REPLACE TEMP VIEW deleted_values AS
SELECT t1.*, true AS isDeleted
FROM dictionary.table t1
ANTI JOIN table_metadata t2
ON t1.schemaName = t2.database
AND t1.tableName = t2.table
--filter for databases landed
WHERE t1.schemaName IN (SELECT t.database FROM table_metadata t)
;
--update deleted flag.
MERGE INTO dictionary.table t1
USING deleted_values t2
ON t1.schemaName = t2.schemaName
AND t1.tableName = t2.tableName
WHEN MATCHED THEN UPDATE SET
t1.isDeleted=True