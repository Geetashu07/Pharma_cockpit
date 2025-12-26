create or replace temporary view staging_rbgifts as    
select   
concat("Veeva_",Country,"_",RBGiftsSrcId) as RBGiftsId,
RBGiftsSrcId,
Country,
concat("Veeva_",Country,"_",ExecAccountSrcId) as ExecAccountId,
ExecAccountSrcId,
IsDeleted,
cast(FrequencyCheckCultural as Boolean) as FrequencyCheckCultural,
cast(FrequencyCheckPractice as Boolean) as FrequencyCheckPractice,
SystemDate,
cast(Year as integer) as Year, 
cast(NumberofCulturalGiftsSent as Double) as NumberofCulturalGiftsSent,
cast(NumberOfPracticeRelatedGiftsSent as Double) as NumberOfPracticeRelatedGiftsSent,
cast(TotalValueOfGiftsSent as Double) as TotalValueOfGiftsSent,
CreatedDate,
LastModifiedDate,
cast("Veeva" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile,
concat("Veeva_",Country,"_",SalesRepSrcId) as SalesRepId,
SalesRepSrcId
FROM dedup_rbgifts
where Country in $countries

