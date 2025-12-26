create or replace temporary view dedup_rbgifts AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id AS RBGiftsSrcId,
RB_Country_Code__c AS Country,
RB_Account__c as ExecAccountSrcId,
IsDeleted,
RB_Frequency_Check_Cultural__c as FrequencyCheckCultural,
RB_Frequency_Check_Practice__c as FrequencyCheckPractice,
RB_SystemDate__c as SystemDate,
RB_Year__c  as Year, 
RB_Number_of_Cultural_Gifts_Sent__c  as NumberofCulturalGiftsSent,
RB_Number_of_Practice_Related_Gifts_Sent__c  as NumberOfPracticeRelatedGiftsSent,
RB_Total_Value_of_Gifts_Sent__c  as TotalValueOfGiftsSent,
CreatedDate,
LastModifiedDate,
Source_Filename as SourceFile,
OwnerId as SalesRepSrcId
	
FROM LAND_rbgifts ) as x
WHERE ROWNUM = 1