MERGE INTO $environment.sales_pharma_cockpit_gold.mart_rbgifts as TRG
USING staging_rbgifts
 as SRC
ON TRG.RBGiftsSrcId = SRC.RBGiftsSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
RBGiftsId=SRC.RBGiftsId,
RBGiftsSrcId=SRC.RBGiftsSrcId,
Country=SRC.Country,
ExecAccountId=SRC.ExecAccountId,
ExecAccountSrcId=SRC.ExecAccountSrcId,
IsDeleted=SRC.IsDeleted,
FrequencyCheckCultural=SRC.FrequencyCheckCultural,
FrequencyCheckPractice=SRC.FrequencyCheckPractice,
SystemDate=SRC.SystemDate,
Year=SRC.Year, 
NumberofCulturalGiftsSent=SRC.NumberofCulturalGiftsSent,
NumberOfPracticeRelatedGiftsSent=SRC.NumberOfPracticeRelatedGiftsSent,
TotalValueOfGiftsSent=SRC.TotalValueOfGiftsSent,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Source=SRC.Source,
ETLDate=SRC.ETLDate,
SourceFile=SRC.SourceFile,
SalesRepId = SRC.SalesRepId,
SalesRepSrcId = SRC.SalesRepSrcId,
--UserTerritoryId = SRC.UserTerritoryId,
DQ=NULL,
DQR=NULL



WHEN NOT MATCHED
THEN INSERT (
RBGiftsId,
RBGiftsSrcId,
Country,
ExecAccountId,
ExecAccountSrcId,
IsDeleted,
FrequencyCheckCultural,
FrequencyCheckPractice,
SystemDate,
Year, 
NumberofCulturalGiftsSent,
NumberOfPracticeRelatedGiftsSent,
TotalValueOfGiftsSent,
CreatedDate,
LastModifiedDate,
Source,
ETLDate,
SourceFile,
SalesRepId,
SalesRepSrcId,
--UserTerritoryId,
DQ,
DQR
)
VALUES
(
SRC.RBGiftsId,
SRC.RBGiftsSrcId,
SRC.Country,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.IsDeleted,
SRC.FrequencyCheckCultural,
SRC.FrequencyCheckPractice,
SRC.SystemDate,
SRC.Year, 
SRC.NumberofCulturalGiftsSent,
SRC.NumberOfPracticeRelatedGiftsSent,
SRC.TotalValueOfGiftsSent,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Source,
SRC.ETLDate,
SRC.SourceFile,
SRC.SalesRepId,
SRC.SalesRepSrcId,
--SRC.UserTerritoryId,
null,
null

)