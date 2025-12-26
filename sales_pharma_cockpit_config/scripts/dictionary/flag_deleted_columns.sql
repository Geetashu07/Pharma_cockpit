
--identify deleted values using anti join
CREATE OR REPLACE TEMP VIEW deleted_values AS
SELECT t1.ColumnId,
t1.TableId,
t1.SchemaName,
t1.TableName,
t1.ColumnName,
t1.Description,
t1.IsPartition,
t1.OrdinalPosition,
t1.DataType, true AS isDeleted
FROM $environment.sales_pharma_cockpit_config.dictionary_column t1
ANTI JOIN column_metadata t2
ON t1.schemaName = t2.database
AND t1.columnName = t2.columnName
AND t1.tableName = t2.table
--filter for databases landed
WHERE t1.schemaName IN (SELECT t.database FROM column_metadata t)
;
--update deleted flag.
MERGE INTO $environment.sales_pharma_cockpit_config.dictionary_column  t1
USING deleted_values t2
ON t1.schemaName = t2.schemaName
AND t1.columnName = t2.columnName
AND t1.tableName = t2.tableName
WHEN MATCHED THEN UPDATE SET
t1.isDeleted=True