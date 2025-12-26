MERGE INTO $environment.sales_pharma_cockpit_gold.mart_AccountTerritoryHistory_2 AS TGT
USING merge_stage AS SRC
-- ON TGT.startDate=SRC.startDate AND
ON TGT.hashkey=SRC.hashKey
AND TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
    TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
    TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
    TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
AccountTerritoryId
,SalesTerritoryId
,ExecAccountId
,Source
,ETLDate
,AccountTerritorySrcId
,IsDeleted
,StartDate
,EndDate
,CreatedDate
,LastModifiedDate
,ExecAccountSrcId
,SalesTerritorySrcId
,Country
,SourceFile
,HashKey
,SemanticHashKey
,DQ
,DQR
)
VALUES
(
SRC.AccountTerritoryId
,SRC.BrickId
,SRC.ExecAccountId
,SRC.Source
,SRC.ETLDate
,SRC.AccountTerritorySrcId
,SRC.IsDeleted
,SRC.StartDate
,SRC.EndDate
,SRC.CreatedDate
,SRC.LastModifiedDate
,SRC.ExecAccountSrcId
,SRC.BrickSrcId
,SRC.Country
,SRC.SourceFile
,SRC.HashKey
,SRC.SemanticHashKey
,SRC.DQ
,SRC.DQR
);

-- Update EndDates based on entire dataset (not only newly inserted records)

CREATE OR REPLACE TEMP VIEW startEnd_newEndDate2 AS
SELECT
  Country,
  hashkey,
  ExecAccountId,  
  startDate,
  COALESCE(DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd'), EndDate) AS newEndDate,
  EndDate
FROM (
      SELECT
        Country,
        HashKey,
        startDate,
        EndDate,
        ExecAccountId,
        LAG(startDate, -1) OVER (PARTITION BY ExecAccountId ORDER BY startDate) AS nextStartDate --identify startdate of next record version        
       FROM $environment.sales_pharma_cockpit_gold.mart_AccountTerritoryHistory_2
       WHERE country IN $countries
       AND source ='$source'
);

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_AccountTerritoryHistory_2 AS TGT
USING startEnd_newEndDate2 AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
AND TGT.EndDate <> SRC.NewEndDate
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate