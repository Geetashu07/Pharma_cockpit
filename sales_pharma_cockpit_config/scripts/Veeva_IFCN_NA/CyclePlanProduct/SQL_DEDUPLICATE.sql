create or replace temporary view dedup_cycleplanproduct AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename,
Id,
IsDeleted,
Name,
CreatedDate,
LastModifiedDate,
Cycle_Plan_Channel_vod__c,
Channel_vod__c,
Cycle_Product_vod__c,
External_Id_vod__c,
Last_Calculated_vod__c,
Product_Activity_Goal_vod__c,
Product_Activity_Max_vod__c,
Product_Activity_Remaining_vod__c,
Product_Actual_Activity_vod__c,
Product_Attainment_vod__c,
Product_Interactions_Actual_vod__c,
Product_Interactions_Earned_vod__c,
Product_Interactions_Goal_vod__c,
Product_Name_vod__c,
VExternal_Id_vod__c,
'US' as Country_Code__c,
Null as Detail_Priority_vod__c,
Product_Status_vod__c,
Null as Team_Product_Activity_Goal_vod__c,
Null as Team_Product_Activity_Max_vod__c,
Null as Team_Product_Activity_Remaining_vod__c,
Null as Team_Product_Actual_Activity_vod__c,
Null as Team_Product_Attainment_vod__c,
Null as Team_Product_Interactions_Actual_vod__c,
Null as Team_Product_Interactions_Earned_vod__c,
Null as Team_Product_Interactions_Goal_vod__c,
Null as Team_Product_Status_vod__c,
Null as Activity_Goal_Edit_vod__c,
Null as Cycle_Plan_vod__c,
Null as Detail_Group_Name_vod__c,
Null as Team_Activity_Goal_Edit_vod__c,
Null as zvod_PM_Awareness__c,
Null as zvod_PM_Adoption_Level__c,
Null as zvod_PM_Segment__c,
Null as zvod_PM_RB_Account_Segmentation__c
FROM LAND_cycleplanproduct

) 

WHERE ROWNUM =1