MERGE INTO $environment.sales_pharma_cockpit_gold.mart_Customer AS TGT
USING merge_final_account AS SRC
ON TGT.CustomerId = SRC.AccountId AND TGT.Source='Cegedim 46 File' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.CustomerId = SRC.AccountId,
TGT.CustomerSrcId = SRC.AccountSrcId,
TGT.CustomerFunctionalType = 'CUST_VISIT',
TGT.IsMasterRecord = 'False',
TGT.CustomerCode = NULL,
TGT.CustomerName = NULL,
TGT.CustomerDescription = NULL,
TGT.CustomerSearchType = NULL,
TGT.TradeType = NULL,
TGT.IntlAcctGrpCode = NULL,
TGT.IntlBuyGrpCode = NULL,
TGT.CompanyCode = NULL,
TGT.GroupCompanyCode = NULL,
TGT.Country = SRC.Country,
TGT.Source = SRC.Source,
TGT.SourceFile = SRC.SourceFile,
TGT.IsDeleted = SRC.IsDeleted,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.ETLDate = SRC.ETLDate,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
CustomerId, 
CustomerSrcId, 
Country, 
Source,
CustomerFunctionalType,
IsMasterRecord,
CustomerCode,
CustomerName,
CustomerDescription,
CustomerSearchType,
TradeType,
IntlAcctGrpCode,
IntlBuyGrpCode,
CompanyCode,
GroupCompanyCode,
SourceFile, 
IsDeleted, 
ETLDate, 
LastModifiedDate, 
DQ,
DQR
)
VALUES
(
SRC.AccountId,
SRC.AccountSrcId, 
SRC.Country, 
SRC.Source,
'CUST_VISIT',	
False,
NULL,
NULL,
NULL,
NULL,
NULL,
NULL,
NULL,
NULL,
NULL,
SRC.SourceFile, 
SRC.IsDeleted, 
SRC.ETLDate, 
SRC.LastModifiedDate, 
SRC.DQ,
SRC.DQR
);