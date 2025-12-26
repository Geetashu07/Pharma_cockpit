create or replace temporary view dedup_rbgiftsline AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id AS RBGiftsLineSrcId,
RB_HCP_Gift__c AS RBGiftsSrcId,
IsDeleted,
RB_Approval_Status__c as ApprovalStatus,
RB_Description_of_Gift__c as DescriptionOfGift,
RB_Gift_Type__c as GiftType,
RB_Occasion__c as Occasion,
RB_Occasion_subtype__c as OccasionSubType,
RB_Purpose_of_Gift__c as PurposeOfGift,
RB_Reason_for_Gift__c as ReasonForGift,
RB_Remark__c as Remark,
RB_Value_of_Gift__c as ValueOfGift,
RB_Why_Gift_is_Appropriate__c as WhyGiftIsAppropriate,
CurrencyIsoCode as CurrencyIsoCode,
RB_Estimated_Cost_of_Gift__c as EstimatedCostOfGift,
RB_Converted_Currency_Amount__c  as ConvertedCurrencyAmount,
CreatedDate,
LastModifiedDate,
Source_Filename as SourceFile
	
FROM LAND_rbgiftsline ) as x
WHERE ROWNUM = 1