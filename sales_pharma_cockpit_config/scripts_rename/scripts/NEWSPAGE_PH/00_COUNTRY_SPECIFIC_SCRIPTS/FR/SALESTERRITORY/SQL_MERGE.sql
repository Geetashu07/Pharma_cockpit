MERGE INTO mart.SalesTerritoryHistory_2 AS TGT
USING merge_stage AS SRC
ON TGT.hashKey=SRC.hashKey AND TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT 
    (Country,
    SalesTerritoryId,
    SalesTerritorySrcId,
    TerritoryName,
    IsParent,
    ParentTerritoryId,
    ParentTerritorySrcId,
    StartDate,
    EndDate,
    LastModifiedDate,
    SourceFile,
    hashKey,
    semanticHashKey,
    ETLDate,
    source,
    DQ,
    DQR)
VALUES
    (SRC.Country,
    SRC.SalesTerritoryId,
    SRC.SalesTerritorySrcId,
    SRC.TerritoryName,
    SRC.IsParent,
    SRC.ParentTerritoryId,
    SRC.ParentTerritorySrcId,
    SRC.StartDate,
    SRC.EndDate,
    SRC.LastModifiedDate,
    SRC.Source_Filename,
    SRC.hashKey,
    SRC.semanticHashKey,
    SRC.ETLDate,
    SRC.source,
    SRC.DQ,
    SRC.DQR);