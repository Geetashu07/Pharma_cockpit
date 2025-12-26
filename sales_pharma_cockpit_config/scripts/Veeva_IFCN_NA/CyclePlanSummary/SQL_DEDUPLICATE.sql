create or replace temporary view dedup_cycleplansummary AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS CyclePlanSummarySrcId,
Cycle_Plan_vod__c AS CyclePlanSrcId,
Cycle_Channel_vod__c AS CycleChannelSrcId,
IsDeleted AS IsDeleted,
NULL  AS DetailGroupSrcId, --Detail_Group_vod__c
Product_vod__c AS ProductSrcId,
Summary_For_vod__c AS SummaryFor,
Interactions_Goal_vod__c AS InteractionsGoal,
Interactions_Earned_vod__c AS InteractionsEarned,
Attainment_vod__c AS Attainment,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
Status_vod__c AS Status
FROM LAND_cycleplansummary

) as x

WHERE ROWNUM =1