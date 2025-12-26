create or replace temporary view dedup_Assortment as 
select * from (
select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC,date_inserted DESC) as ROWNUM,
Id as AssortmentSrcId,
OwnerId,
IsDeleted,
Name as AssortmentName,
CurrencyIsoCode as CurrencyCode,
RecordTypeId,
CreatedDate,
CreatedById,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
MayEdit,
IsLocked,
LastViewedDate,
LastReferencedDate,
Account_Group_vod__c as AccountGroup, 
Account_Record_Type_vod__c as AccountRecordType,
All_Others_vod__c as AllOthers,
Assortment_Group_vod__c as AssortmentGroup,
End_Date_vod__c as EndDate, 
Order_Record_Type_vod__c as OrderRecordType,
Start_Date_vod__c as StartDate,
Product_Bound_vod__c as ProductBound,
RB_Country_Code__c as CountryCode,
RB_Line_of_Business__c as LineOfBusiness,
External_ID_vod__c AS ExternalId,
Source_Filename as SourceFile
from land_Assortment
)
where ROWNUM = 1
