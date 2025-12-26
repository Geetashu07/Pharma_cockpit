create or replace temporary view dedup_AssortmentLine as 
select * from (
select
row_number() OVER (PARTITION BY (Id, Assortment_vod__c, date_id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as AssortmentLineSrcId,
IsDeleted,
Name as AssortmentLineName,
CurrencyIsoCode as CurrencyCode,
RecordTypeId,
CreatedDate,
CreatedById,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
MayEdit,
IsLocked, 
Assortment_vod__c as AssortmentSrcId,
Parent_Section_vod__c as ParentSection,
Product_vod__c  as Product,
Section_Label_vod__c as SectionLabel,
Sorting_vod__c as Sorting,
External_ID_vod__c as ExternalID,
date_inserted as InsertedDate,
month_id as MonthId,
date_id as DateId,
source,
Source_Filename as SourceFile
from land_AssortmentLine
)
where ROWNUM = 1