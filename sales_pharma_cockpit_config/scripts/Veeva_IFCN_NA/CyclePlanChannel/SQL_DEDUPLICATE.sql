create or replace temporary view dedup_cyclePlanChannel AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id,
IsDeleted,
Name,
Source_Filename,
CreatedDate,
LastModifiedDate,
Cycle_Plan_Target_vod__c,
Channel_Activity_Actual_vod__c,
Channel_Activity_Goal_vod__c,
Channel_Activity_Max_vod__c,
Channel_Activity_Remaining_vod__c,
Channel_Attainment_vod__c,
Channel_Interactions_Actual_vod__c,
Channel_Interactions_Earned__c,
Channel_Interactions_Goal_vod__c,
Channel_vod__c,
Cycle_Channel_vod__c,
External_Id_vod__c,
Last_Calculated_vod__c,
Product_Attainment_vod__c,
Product_Interactions_Earned_vod__c,
Product_Interactions_Goal_vod__c,
VExternal_Id_vod__c,
NULL as Country_Code__c,
Channel_Status_vod__c as Channel_Status_vod__c,
NULL as Team_Channel_Activity_Actual_vod__c,
NULL as Team_Channel_Activity_Goal_vod__c,
NULL as Team_Channel_Activity_Max_vod__c,
NULL as Team_Channel_Activity_Remaining_vod__c,
NULL as Team_Channel_Attainment_vod__c,
NULL as Team_Channel_Interactions_Actual_vod__c,
NULL as Team_Channel_Interactions_Earned_vod__c,
NULL as Team_Channel_Interactions_Goal_vod__c,
NULL as Team_Channel_Status_vod__c,
NULL as Activity_Goal_Edit_vod__c,
NULL as Cycle_Plan_vod__c,
NULL as Team_Activity_Goal_Edit_vod__c
FROM LAND_cyclePlanChannel
) 

WHERE ROWNUM =1