CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT
    t1.HashKey,
    SemanticHashKey,
    SalesTerritoryId,
    SalesTerritorySrcId,
    TerritoryName,
    ParentTerritoryId,
    ParentTerritorySrcId,
    ExternalId,
    t1.StartDate,
    t1.EndDate,
    NULL AS TerritoryCategory,
    Source_Filename,
    ETLDate,
    Source,
    Country,
    NULL AS DQ,
    NULL AS DQR
FROM startEnd t1
LEFT JOIN stage_salesterritory t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE Country in $countries;


MERGE INTO mart.salesterritoryhistory_2 AS TGT
USING merge_final AS SRC
ON TGT.hashKey=SRC.hashKey 
AND TGT.Source='Newspage_HC' 
AND TGT.Country in $countries 
AND TGT.Country = SRC.Country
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
    Source_Filename,
    ETLDate,
    Source,
    Country,
    DQ,
    DQR);