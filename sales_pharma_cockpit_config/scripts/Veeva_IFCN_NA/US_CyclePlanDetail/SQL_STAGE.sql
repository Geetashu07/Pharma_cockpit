create or replace temporary view staging_us_cycleplandetail as    
select   

Total_Actual_Details_vod__c,
Total_Attainment_vod__c,
Total_Planned_Details_vod__c,
Total_Remaining_vod__c,
Total_Scheduled_Details_vod__c,
Id as CycleDetailId,
Cycle_Plan_Target_vod__c,
CreatedDate,
LastModifiedDate,
Name ,
Product_vod__c as ProductSrcId,
Attainment_vod__c as ProductInteractionAttainment,
Actual_Details_vod__c as ProductInteractionsActual,
Actual_Details_vod__c as ProductInteractionsEarned,
Planned_Details_vod__c as ProductInteractionsGoal,
NULL as Source_Filename,
IsDeleted,

cast('Veeva_IFCN_NA' as STRING) as Source


FROM dedup_us_cycleplandetail
where rownum = 1
