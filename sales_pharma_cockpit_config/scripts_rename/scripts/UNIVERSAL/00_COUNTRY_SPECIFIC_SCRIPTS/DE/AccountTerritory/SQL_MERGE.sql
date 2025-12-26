MERGE INTO $environment.accountterritoryhistory_2 as TRG
USING  staging  as SRC

ON TRG.AccountTerritorySrcId = SRC.AccountTerritorySrcId  
and TRG.StartDate = SRC.ResponsibilityStartDate
and TRG.Source= '$source'
and TRG.Country in $countries 
and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET

AccountTerritoryId = SRC.AccountTerritoryId,
AccountTerritorySrcId = SRC.AccountTerritorySrcId,
StartDate = SRC.ResponsibilityStartDate, 
EndDate = COALESCE(SRC.ResponsibilityEndDate, date_format(CURRENT_TIMESTAMP(), 'yyyyMMdd')) ,
SalesTerritoryId = SRC.SalesTerritoryId,
SalesTerritorySrcId = SRC.SalesTerritorySrcId,
ExecAccountId = SRC.ExecAccountId,
ExecAccountSrcId = SRC.ExecAccountSrcId,
Country = SRC.Country,
Source = SRC.Source,
CreatedById = SRC.CreatedById, 
CreatedDate = SRC.CreatedDate,
LastModifiedById = SRC.LastModifiedById,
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
LastModifiedById,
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
SRC.ResponsibilityStartDate, 
COALESCE(SRC.ResponsibilityEndDate, date_format(CURRENT_TIMESTAMP(), 'yyyyMMdd')) ,
SRC.SalesTerritoryId,
SRC.SalesTerritorySrcId,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.Country,
SRC.Source,
SRC.CreatedById, 
SRC.CreatedDate,
SRC.LastModifiedById,
SRC.ETLDate,
SRC.OwnerId, 
SRC.IsDeleted, 
SRC.SourceFile,
NULL,
NULL
)