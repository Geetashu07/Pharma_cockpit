MERGE INTO mart.userterritoryhistory_2 AS TGT
USING merge_final AS SRC
ON TGT.hashKey=SRC.hashKey AND TGT.Source=SRC.Country AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(UserTerritoryId,
UserTerritorySrcId,
SalesRepId,
SalesRepSrcId,
SalesTerritoryId,
SalesTerritorySrcId,
IsActive,
StartDate,
EndDate,
Source_Filename,
hashKey,
ETLDate,
source,
Country,
DQ,
DQR
)
VALUES
(UserTerritoryId,
UserTerritorySrcId,
SalesRepId,
SalesRepSrcId,
SalesTerritoryId,
SalesTerritorySrcId,
IsActive,
StartDate,
EndDate,
SourceFile,
hashKey,
ETLDate,
source,
Country,
DQ,
DQR)
