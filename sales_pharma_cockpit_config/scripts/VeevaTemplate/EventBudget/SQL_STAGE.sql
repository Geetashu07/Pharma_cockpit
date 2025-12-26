create or replace temporary view staging_eventbudget as    
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
EventBudgetSrcId,
IsDeleted,
EventSrcId ,
Currency,
BudgetName,
Budget,
cast(Estimate as DOUBLE) as Estimate,
cast(Committed as DOUBLE) as Committed,
cast(EstimatedRemaining as DOUBLE) as EstimatedRemaining,
cast(Actual as DOUBLE) as Actual,
cast(EventCanceled as BOOLEAN) as EventCanceled,
CreatedDate,
LastModifiedDate


FROM dedup_eventbudget 
