create or replace temporary view staging_rbgiftsline as    
select   
RBGiftsLineSrcId,
RBGiftsSrcId,
IsDeleted,
ApprovalStatus,
DescriptionOfGift,
GiftType,
Occasion,
OccasionSubType,
PurposeOfGift,
ReasonForGift,
Remark,
cast(ValueOfGift as DOUBLE) as ValueOfGift,
WhyGiftIsAppropriate,
CurrencyIsoCode,
cast(EstimatedCostOfGift as DOUBLE) as EstimatedCostOfGift,
ConvertedCurrencyAmount,
CreatedDate,
LastModifiedDate,
cast("Veeva" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile

FROM dedup_rbgiftsline


