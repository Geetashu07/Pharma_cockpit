create or replace temporary view dedup_eventbudget AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS EventBudgetSrcId,
IsDeleted AS IsDeleted,
Event_vod__c AS EventSrcId ,
CurrencyIsoCode AS Currency,
Budget_Name_vod__c AS BudgetName,
Budget_vod__c AS Budget,
Estimate_vod__c AS Estimate,
Committed_vod__c AS Committed,
Estimated_Remaining_vod__c AS EstimatedRemaining,
Actual_vod__c AS Actual,
Event_Canceled_vod__c AS EventCanceled,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate
FROM LAND_eventbudget
) as x

WHERE ROWNUM =1