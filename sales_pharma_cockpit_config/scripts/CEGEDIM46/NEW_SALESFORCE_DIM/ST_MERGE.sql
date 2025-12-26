MERGE INTO $environment.sales_pharma_cockpit_gold.mart_salesterritoryhistory_2 AS TGT
USING merge_final AS SRC
ON TGT.hashKey=SRC.hashKey AND TGT.Source= '$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
    HashKey,
    SemanticHashKey,
    SalesTerritoryId,
    SalesTerritorySrcId,
    TerritoryName,
    ParentTerritoryId,
    ParentTerritorySrcId,
    ExternalId,
    StartDate,
    EndDate,
    TerritoryCategory,
    SourceFile,
    ETLDate,
    Source,
    Country,
    DQ,
    DQR
)
VALUES
(HashKey,
    SemanticHashKey,
    SalesTerritoryId,
    SalesTerritorySrcId,
    TerritoryName,
    ParentTerritoryId,
    ParentTerritorySrcId,
    ExternalId,
    StartDate,
    EndDate,
    TerritoryCategory,
    SourceFile,
    ETLDate,
    Source,
    Country,
    DQ,
    DQR)