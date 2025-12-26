MERGE INTO $environment.sales_pharma_cockpit_gold.mart_rbgiftsline as TRG
USING (
Select s.*,concat("Veeva_",r.Country,"_",s.RBGiftsLineSrcId) as RBGiftsLineId,concat("Veeva_",r.Country,"_",s.RBGiftsSrcId) as RBGiftsId,r.Country from 
staging_rbgiftsline as s join $environment.sales_pharma_cockpit_gold.mart_rbgifts as r on s.RBGiftsSrcId=r.RBGiftsSrcId and r.Source = 'Veeva' and r.Country in $countries
)as SRC
ON TRG.RBGiftsLineSrcId = SRC.RBGiftsLineSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED  THEN
UPDATE SET
RBGiftsLineId=SRC.RBGiftsLineId,
RBGiftsLineSrcId=SRC.RBGiftsLineSrcId,
RBGiftsId=SRC.RBGiftsId,
RBGiftsSrcId=SRC.RBGiftsSrcId,
Country=SRC.Country,
IsDeleted=SRC.IsDeleted,
ApprovalStatus=SRC.ApprovalStatus,
DescriptionOfGift=SRC.DescriptionOfGift,
GiftType=SRC.GiftType,
Occasion=SRC.Occasion,
OccasionSubType=SRC.OccasionSubType,
PurposeOfGift=SRC.PurposeOfGift,
ReasonForGift=SRC.ReasonForGift,
Remark=SRC.Remark,
ValueOfGift=SRC.ValueOfGift,
WhyGiftIsAppropriate=SRC.WhyGiftIsAppropriate,
CurrencyIsoCode=SRC.CurrencyIsoCode,
EstimatedCostOfGift=SRC.EstimatedCostOfGift,
ConvertedCurrencyAmount=SRC.ConvertedCurrencyAmount,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Source=SRC.Source,
ETLDate=SRC.ETLDate,
SourceFile=SRC.SourceFile,
DQ=NULL,
DQR=NULL


WHEN NOT MATCHED
THEN INSERT (
RBGiftsLineId,
RBGiftsLineSrcId,
RBGiftsId,
RBGiftsSrcId,
Country,
IsDeleted,
ApprovalStatus,
DescriptionOfGift,
GiftType,
Occasion,
OccasionSubType,
PurposeOfGift,
ReasonForGift,
Remark,
ValueOfGift,
WhyGiftIsAppropriate,
CurrencyIsoCode,
EstimatedCostOfGift,
ConvertedCurrencyAmount,
CreatedDate,
LastModifiedDate,
Source,
ETLDate,
SourceFile,
DQ,
DQR

)
VALUES
(
SRC.RBGiftsLineId,
SRC.RBGiftsLineSrcId,
SRC.RBGiftsId,
SRC.RBGiftsSrcId,
SRC.Country,
SRC.IsDeleted,
SRC.ApprovalStatus,
SRC.DescriptionOfGift,
SRC.GiftType,
SRC.Occasion,
SRC.OccasionSubType,
SRC.PurposeOfGift,
SRC.ReasonForGift,
SRC.Remark,
SRC.ValueOfGift,
SRC.WhyGiftIsAppropriate,
SRC.CurrencyIsoCode,
SRC.EstimatedCostOfGift,
SRC.ConvertedCurrencyAmount,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Source,
SRC.ETLDate,
SRC.SourceFile,
null,
null

)