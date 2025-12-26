create or replace temporary view staging_eventexpenseline  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
EventExpenseLineSrcId,
EventExpenseSrcId,
EventSrcId,
EventBudgetSrcId,
ExpenseEstimateSrcId,
IsDeleted,
Description,
ExpenseTypeCode,
ExpenseTypeName,
cast(Actual AS double) AS Actual,
cast(Committed AS double) AS Committed,
CreatedDate,
LastModifiedDate
FROM dedup_eventexpenseline

