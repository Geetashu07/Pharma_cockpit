
--identify deleted values using anti join
CREATE OR REPLACE TEMP VIEW deleted_values AS
SELECT t1.TableId,
t1.SchemaName,
t1.TableName,
t1.Description,
t1.Location,
t1.CreateStatement,
t1.IsView,
t1.TableFormat,
t1.IsPartitioned,
t1.PartitionColumns,
t1.NumFiles,
t1.SizeInBytes, true AS isDeleted
FROM $environment.sales_pharma_cockpit_config.dictionary_table t1
ANTI JOIN table_metadata t2
ON t1.schemaName = t2.database
AND t1.tableName = t2.table
--filter for databases landed
WHERE t1.schemaName IN (SELECT t.database FROM table_metadata t)
;
--update deleted flag.
MERGE INTO $environment.sales_pharma_cockpit_config.dictionary_table t1
USING deleted_values t2
ON t1.schemaName = t2.schemaName
AND t1.tableName = t2.tableName
WHEN MATCHED THEN UPDATE SET
t1.isDeleted=True