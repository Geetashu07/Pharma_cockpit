MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2 AS TGT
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
    GeotreeLevel,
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
    SRC.GeotreeLevel,
    SRC.LastModifiedDate,
    SRC.Source_Filename,
    SRC.hashKey,
    SRC.semanticHashKey,
    SRC.ETLDate,
    SRC.source,
    SRC.DQ,
    SRC.DQR);

CREATE OR REPLACE TEMP VIEW startEnd_newEndDate2 AS
SELECT DISTINCT
  Country,
  hashkey,
  SalesTerritoryId,  
  startDate,
  COALESCE(DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd'), EndDate) AS newEndDate,
  EndDate
FROM (
      SELECT
        Country,
        HashKey,
        startDate,
        EndDate,
        SalesTerritoryId,
        LAG(startDate, -1) OVER (PARTITION BY SalesTerritoryId ORDER BY startDate) AS nextStartDate --identify startdate of next record version        
       FROM $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2
       WHERE country IN $countries
       AND source ='$source'
);

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2 AS TGT
USING startEnd_newEndDate2 AS SRC
ON TGT.hashKey = SRC.hashKey
    AND TGT.country = SRC.country
    AND TGT.country in $countries
    AND TGT.source = '$source'
    AND TGT.EndDate <> SRC.NewEndDate
WHEN MATCHED THEN UPDATE SET
    TGT.EndDate = SRC.NewEndDate;

DELETE
FROM $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2
WHERE Source = '$source' AND Country IN $countries
    AND StartDate > EndDate