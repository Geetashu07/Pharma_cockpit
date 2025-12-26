--where target column already exists update column metadata (data type, ispartitioned)
--when column does not exist insert data
-- create default value for isKey
--ignore other columns, they are edited by other etl processes

MERGE INTO $environment.sales_pharma_cockpit_config.dictionary_column  AS TGT
USING column_metadata AS SRC
ON TGT.schemaName = SRC.database
AND TGT.columnName = SRC.columnName
AND TGT.tableName = SRC.table 
WHEN MATCHED THEN UPDATE SET
TGT.DataType=SRC.DataType,
TGT.isPartition=SRC.IsPartition,
TGT.IsDeleted=False,
TGT.Description=CASE WHEN SRC.Description='None' THEN NULL ELSE SRC.Description END,
TGT.ordinalPosition=SRC.ordinalPosition
WHEN NOT MATCHED THEN INSERT
(ColumnId,
TableId,
schemaName,
TableName,
ColumnName,
DataType,
IsPartition,
ordinalPosition,
Description,
isDeleted)
VALUES
(CONCAT_WS('.', SRC.database, SRC.Table, SRC.columnName),
CONCAT_WS('.', SRC.database, SRC.Table),
SRC.database,
SRC.table,
SRC.columnName,
SRC.DataType,
SRC.IsPartition,
SRC.ordinalPosition,
CASE WHEN SRC.Description='None' THEN NULL ELSE SRC.Description END,
False
)