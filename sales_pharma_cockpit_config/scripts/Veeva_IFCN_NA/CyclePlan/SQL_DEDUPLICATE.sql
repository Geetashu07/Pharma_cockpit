create or replace temporary view dedup_cycleplan AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS CyclePlanSrcId,
Cycle_vod__c AS CycleSrcId,
NULL AS Country, --Country_Code__c
Territory_vod__c AS SalesTerritorySrcId, -- Territory_vod__c,
IsDeleted AS IsDeleted,
Start_Date_vod__c AS StartDate,
End_Date_vod__c AS EndDate,
Status_vod__c AS Status,
Days_Total_vod__c AS DaysTotal, 
Days_Remaining_vod__c AS DaysRemaining,
Percent_Cycle_Completed_vod__c AS PercentCycleCompleted,
Channel_Interaction_Status_vod__c AS ChannelInteractionStatus,
Channel_Interactions_Goal_vod__c AS ChannelInteractionsGoal,
Channel_Interactions_Earned_vod__c AS ChannelInteractionsEarned,
Channel_Interaction_Attainment_vod__c AS ChannelInteractionAttainment,
Product_Interactions_Goal_vod__c AS ProductInteractionsGoal,
Product_Interactions_Earned_vod__c AS ProductInteractionsEarned, 
Product_Interaction_Attainment_vod__c AS ProductInteractionAttainment, 
Product_Interaction_Status_vod__c AS ProductInteractionStatus, 
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
OwnerId as SalesRepSrcId,
NULL as ActualCalls, --RB_Actual_Calls_A__c
NULL as TargetedCalls, --RB_Total_Call_Target_A__c 
NULL as TotalTargets --RB_Total_Targets_A__c 
FROM LAND_cycleplan

) as x

WHERE ROWNUM =1