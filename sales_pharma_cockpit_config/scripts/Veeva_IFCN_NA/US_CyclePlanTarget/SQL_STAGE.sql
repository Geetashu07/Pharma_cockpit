create or replace temporary view staging_us_cycleplantarget as    
select   

Id as CyclePlanTargetSrcId,
Cycle_Plan_vod__c as CyclePlanSrcId,
Account_ID_mjn__c as ExecAccountSrcId ,
Id as CyclePlanTarget,
Actual_Calls_vod__c,
Planned_Calls_vod__c,
Remaining_vod__c,
IsDeleted,
Account_Status_mjn__c as Status,
zvod_ADDRESS_City_vod__c AS Address ,
zvod_ACCOUNT_Segmentation_mjn__c AS Segmentation_LOV ,
CreatedById,
CreatedDate,
LastModifiedById,
LastModifiedDate,
SystemModstamp,
cast('Veeva_IFCN_NA' as STRING) as Source

FROM dedup_us_cycleplantarget
where rownum = 1
