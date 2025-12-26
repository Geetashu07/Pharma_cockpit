create or replace temporary view dedup_cycleplantarget AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS CyclePlanTargetSrcId,
Cycle_Plan_vod__c AS CyclePlanSrcId,
Target_vod__c AS ExecAccountSrcId,
IsDeleted AS IsDeleted,
Country_Code__c AS Country,
Status_vod__c AS Status,
zvod_ACCOUNT_RB_Segmentation__c AS Segmentation_LOV,
zvod_ADDRESS_City_vod__c AS Address,
Channel_Interactions_Max_vod__c AS ChannelInteractionsMax,
Channel_Interactions_Goal_vod__c AS ChannelInteractionsGoal,
Channel_Interactions_Earned_vod__c AS ChannelInteractionsEarned,
Channel_Interactions_Remaining_vod__c AS ChannelInteractionsRemaining,
Channel_Interactions_Actual_vod__c AS ChannelInteractionsActual,
Channel_Attainment_vod__c AS ChannelAttainment,
Channel_Status_vod__c AS ChannelStatus,
Product_Interactions_Goal_vod__c AS ProductInteractionsGoal,
Product_Interactions_Earned_vod__c AS ProductInteractionsEarned,
Product_Attainment_vod__c AS ProductAttainment,
Product_Status_vod__c AS ProductStatus,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
External_Id_vod__c AS ExternalId
FROM LAND_cycleplantarget

) as x

WHERE ROWNUM =1