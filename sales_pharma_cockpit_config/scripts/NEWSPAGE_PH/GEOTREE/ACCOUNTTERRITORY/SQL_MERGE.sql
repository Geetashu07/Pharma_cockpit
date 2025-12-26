MERGE INTO $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2 AS TRG
USING merge_final_account_territory AS SRC
ON TRG.hashKey=SRC.hashKey AND TRG.Source='$source' AND TRG.Country in $countries AND TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
  TRG.startDate = ARRAY_MIN(ARRAY(TRG.StartDate, SRC.StartDate)),
  TRG.EndDate = ARRAY_MAX(ARRAY(TRG.EndDate, SRC.EndDate)),
  TRG.ETLDate = SRC.ETLDate
WHEN NOT MATCHED THEN INSERT
(AccountTerritoryId,
AccountTerritorySrcId,
StartDate,
EndDate,
SalesTerritoryId,
SalesTerritorySrcId,
ExecAccountId,
ExecAccountSrcId,
HashKey,
SemanticHashKey,
Country,
Source,
CreatedDate,
LastModifiedDate,
ETLDate,
IsDeleted,
SourceFile,
DQ,
DQR)
VALUES
(SRC.AccountTerritoryId,
SRC.AccountTerritorySrcId,
SRC.StartDate, 
SRC.EndDate,
SRC.SalesTerritoryId,
SRC.SalesTerritorySrcId,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.HashKey,
SRC.SemanticHashKey,
SRC.Country,
SRC.Source,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ETLDate,
SRC.IsDeleted, 
SRC.SourceFile,
NULL,
NULL);

-- For each record, the EndDate is updated to be (next record's StartDate - 1 day)
CREATE OR REPLACE TEMP VIEW startEnd_newEndDate2 AS
SELECT DISTINCT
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
       FROM $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2
       WHERE country IN $countries
       AND source ='$source'
);

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2 AS TGT
USING startEnd_newEndDate2 AS SRC
ON TGT.hashKey = SRC.hashKey
    AND TGT.country = SRC.country
    AND TGT.country in $countries
    AND TGT.source = '$source'
    AND TGT.EndDate <> SRC.NewEndDate
WHEN MATCHED THEN UPDATE SET
    TGT.EndDate = SRC.NewEndDate