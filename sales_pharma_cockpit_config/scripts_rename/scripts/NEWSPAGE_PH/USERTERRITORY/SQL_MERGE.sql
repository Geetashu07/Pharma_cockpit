CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT UserTerritoryId
       , UserTerritorySrcId
       , SalesRepId
       , SalesRepSrcId
       , SalesTerritoryId
       , SalesTerritorySrcId
       , IsActive
       , t1.StartDate
       , t1.EndDate
       , LastModifiedDate
       , LastModifiedById
       , ETLDate
       , date_id
       , Country
       , Source
       , Source_Filename
       , t1.HashKey
       , NULL AS DQ
       , NULL AS DQR
       , NULL AS ManualTeamOverride
FROM startEnd t1
LEFT JOIN staging_userterritory_hash t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries;


MERGE INTO mart.userterritoryhistory_2 AS TGT
USING merge_final AS SRC
ON TGT.hashKey=SRC.hashKey AND TGT.Source='Newspage_PH' AND TGT.Country in $countries AND TGT.Country = SRC.Country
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
Source_Filename,
hashKey,
ETLDate,
source,
Country,
DQ,
DQR)