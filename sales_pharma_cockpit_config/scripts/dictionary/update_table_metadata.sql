
CREATE OR REPLACE TEMP VIEW stage_column_metadata AS
SELECT 
name AS tableId,
t1.database AS databaseName,
t1.table AS tableName,
CASE WHEN t1.Description ='None' THEN null ELSE t1.Description END AS description,
CASE WHEN t1.location ='None' THEN null ELSE t1.location END AS tableLocation,
t2.createStatement,
CASE WHEN t1.format = 'view' THEN true ELSE FALSE END AS isView,
t1.format as tableFormat,
CASE WHEN t1.partitionColumns = 'None' THEN false ELSE true END AS isPartitioned,
CASE WHEN t1.partitionColumns ='None' THEN null ELSE t1.partitionColumns END AS partitionColumns,
numFiles,
sizeInBytes,
False AS isDeleted
FROM table_metadata t1
LEFT JOIN Create_Metadata t2
ON t1.database=t2.database
AND t1.table=t2.table

;
MERGE INTO $environment.sales_pharma_cockpit_config.dictionary_table TGT USING
stage_column_metadata AS SRC
ON TGT.schemaName = SRC.databaseName
AND TGT.tableName = SRC.tableName 
WHEN MATCHED THEN UPDATE SET
--do not update description on merge, dictionary is source of truth
TGT.location = SRC.TableLocation,
TGT.createStatement=SRC.createStatement,
TGT.isView = SRC.isView,
TGT.tableFormat = SRC.tableFormat,
TGT.isPartitioned = SRC.isPartitioned,
TGT.partitionColumns = SRC.partitionColumns,
TGT.numFiles = SRC.numFiles,
TGT.sizeInBytes = SRC.sizeInBytes,
TGT.isDeleted = SRC.isDeleted
WHEN NOT MATCHED THEN INSERT 
(
TGT.TableId,
TGT.SchemaName,
TGT.TableName,
TGT.Description,
TGT.Location,
TGT.createStatement,
TGT.IsView,
TGT.TableFormat,
TGT.IsPartitioned,
TGT.partitionColumns,
TGT.numFiles,
TGT.sizeInBytes,
TGT.isDeleted
)
VALUES
(
SRC.TableId,
SRC.databaseName,
SRC.TableName,
SRC.Description,
SRC.TableLocation,
SRC.createStatement,
SRC.IsView,
SRC.TableFormat,
SRC.IsPartitioned,
SRC.partitionColumns,
SRC.numFiles,
SRC.sizeInBytes,
SRC.isDeleted
)