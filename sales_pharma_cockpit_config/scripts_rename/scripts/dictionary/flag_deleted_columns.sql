
--identify deleted values using anti join
CREATE OR REPLACE TEMP VIEW deleted_values AS
SELECT t1.*, true AS isDeleted
FROM dictionary.column t1
ANTI JOIN column_metadata t2
ON t1.schemaName = t2.database
AND t1.columnName = t2.columnName
AND t1.tableName = t2.table
--filter for databases landed
WHERE t1.schemaName IN (SELECT t.database FROM column_metadata t)
;
--update deleted flag.
MERGE INTO dictionary.column t1
USING deleted_values t2
ON t1.schemaName = t2.schemaName
AND t1.columnName = t2.columnName
AND t1.tableName = t2.tableName
WHEN MATCHED THEN UPDATE SET
t1.isDeleted=True