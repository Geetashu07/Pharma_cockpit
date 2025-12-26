MERGE INTO mart.accountterritoryhistory_2 as TRG
USING  merge_final_account_territory  as SRC

ON TRG.AccountTerritorySrcId = SRC.AccountTerritorySrcId  
-- and TRG.StartDate = SRC.StartDate
and TRG.Source = '$source' 
and TRG.Country in $countries 
and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET

AccountTerritoryId = SRC.AccountTerritoryId,
AccountTerritorySrcId = SRC.AccountTerritorySrcId,
startDate = ARRAY_MIN(ARRAY(TRG.StartDate, SRC.StartDate)),
EndDate = ARRAY_MAX(ARRAY(TRG.EndDate, SRC.EndDate)),
SalesTerritoryId = SRC.SalesTerritoryId,
SalesTerritorySrcId = SRC.SalesTerritorySrcId,
ExecAccountId = SRC.ExecAccountId,
ExecAccountSrcId = SRC.ExecAccountSrcId,
Country = SRC.Country,
Source = SRC.Source,
CreatedById = SRC.CreatedById, 
CreatedDate = SRC.CreatedDate,
LastModifiedDate = SRC.LastModifiedDate,
ETLDate = SRC.ETLDate,
OwnerId = SRC.OwnerId, 
IsDeleted = SRC.IsDeleted, 
SourceFile = SRC.SourceFile,
DQ=NULL,
DQR=NULL

WHEN NOT MATCHED
THEN INSERT (
AccountTerritoryId,
AccountTerritorySrcId,
StartDate,
EndDate,
SalesTerritoryId,
SalesTerritorySrcId,
ExecAccountId,
ExecAccountSrcId,
Country,
Source,
CreatedById,
CreatedDate,
LastModifiedDate,
ETLDate,
OwnerId,
IsDeleted,
SourceFile,
DQ,
DQR
)
--placeholder
VALUES
(
SRC.AccountTerritoryId,
SRC.AccountTerritorySrcId,
SRC.StartDate, 
SRC.EndDate,
SRC.SalesTerritoryId,
SRC.SalesTerritorySrcId,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.Country,
SRC.Source,
SRC.CreatedById, 
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ETLDate,
SRC.OwnerId, 
SRC.IsDeleted, 
SRC.SourceFile,
NULL,
NULL
)