create or replace temporary view dedup_eventexpenseline AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS EventExpenseLineSrcId,
Expense_Header_vod__c AS EventExpenseSrcId,
Event_vod__c AS EventSrcId,
Event_Budget_vod__c AS EventBudgetSrcId,
Expense_Estimate_vod__c AS ExpenseEstimateSrcId,
IsDeleted AS IsDeleted,
Description_vod__c AS Description,
Expense_Type_Code_vod__c AS ExpenseTypeCode,
Expense_Type_Name_vod__c AS ExpenseTypeName,
Actual_vod__c AS Actual,
Committed_vod__c AS Committed,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate
FROM LAND_eventexpenseline

) as x

WHERE ROWNUM =1