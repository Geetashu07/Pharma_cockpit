create or replace temporary view dedup_InventoryMonitoring as 
select * from (
select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC,date_inserted DESC) as ROWNUM,
Id as InventoryMonitoringSrcId,
IsDeleted,
Name as InventoryMonitoringName,
CurrencyIsoCode as CurrencyCode,
--RecordTypeId,
CreatedDate,
CreatedById,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
MayEdit,
IsLocked,
--LastViewedDate,
--LastReferencedDate,
Account_vod__c as Account,
DateTime_vod__c as DateTime,
Entity_Reference_Id_vod__c as EntityReferenceId,
Lock_vod__c as Lock,
Mobile_Created_Datetime_vod__c as MobileCreatedDatetime,
Mobile_ID_vod__c as MobileID,
Mobile_Last_Modified_Datetime_vod__c as MobileLastModifiedDatetime,
Notes_vod__c as Notes,
Status_vod__c as Status,
Call2_vod__c as CallSrcId,
--Contract_vod__c as Contract,
Inventory_Monitoring_Date_vod__c as InventoryMonitoringDate,
--Parent_Inventory_Monitoring_ID_vod__c as ParentInventoryMonitoringID,
--zvod_Photo_Tag_vod__c as PhotoTag,
Assortment_vod__c as AssortmentSrcId,
--RB_PH_ES_Is_Storecheck_Related__c as IsStorecheckRelated,
--RB_PH_End_Date__c as EndDate,
--RB_PH_Start_Date__c as StartDate,
-- RB_PH_User__c as User,
Source_Filename as SourceFile
from land_InventoryMonitoring
)
where ROWNUM = 1
and AssortmentSrcId is not null