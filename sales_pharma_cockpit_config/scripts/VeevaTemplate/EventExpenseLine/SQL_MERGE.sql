
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_eventexpenseline as TRG
USING 
(select s.*,concat("Veeva_",e.Country,"_",s.EventExpenseLineSrcId) AS EventExpenseLineId,concat("Veeva_",e.Country,"_",s.EventExpenseSrcId) AS EventExpenseId,concat("Veeva_",e.Country,"_",s.EventSrcId) AS EventId,concat("Veeva_",e.Country,"_",s.EventBudgetSrcId) AS EventBudgetId,concat("Veeva_",e.Country,"_",s.ExpenseEstimateSrcId) AS ExpenseEstimateId,e.Country from 
staging_eventexpenseline as s join $environment.sales_pharma_cockpit_gold.mart_Event as e on s.EventSrcId=e.EventSrcId and e.Source = 'Veeva' and e.Country in $countries)
AS SRC
ON TRG.EventExpenseLineSrcId= SRC.EventExpenseLineSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
EventExpenseLineId=SRC.EventExpenseLineId,
EventExpenseLineSrcId=SRC.EventExpenseLineSrcId,
EventExpenseId=SRC.EventExpenseId,
EventExpenseSrcId=SRC.EventExpenseSrcId,
EventId=SRC.EventId,
EventSrcId=SRC.EventSrcId,
EventBudgetId=SRC.EventBudgetId,
EventBudgetSrcId=SRC.EventBudgetSrcId,
ExpenseEstimateId=SRC.ExpenseEstimateId,
ExpenseEstimateSrcId=SRC.ExpenseEstimateSrcId,
IsDeleted=SRC.IsDeleted,
Description=SRC.Description,
ExpenseTypeCode=SRC.ExpenseTypeCode,
ExpenseTypeName=SRC.ExpenseTypeName,
Actual=SRC.Actual,
Committed=SRC.Committed,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Country=SRC.Country,
DQ=NULL,
DQR=NULL


WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
EventExpenseLineId,
EventExpenseLineSrcId,
EventExpenseId,
EventExpenseSrcId,
EventId,
EventSrcId,
EventBudgetId,
EventBudgetSrcId,
ExpenseEstimateId,
ExpenseEstimateSrcId,
IsDeleted,
Description,
ExpenseTypeCode,
ExpenseTypeName,
Actual,
Committed,
CreatedDate,
LastModifiedDate,
Country,
DQ,
DQR

)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.EventExpenseLineId,
SRC.EventExpenseLineSrcId,
SRC.EventExpenseId,
SRC.EventExpenseSrcId,
SRC.EventId,
SRC.EventSrcId,
SRC.EventBudgetId,
SRC.EventBudgetSrcId,
SRC.ExpenseEstimateId,
SRC.ExpenseEstimateSrcId,
SRC.IsDeleted,
SRC.Description,
SRC.ExpenseTypeCode,
SRC.ExpenseTypeName,
SRC.Actual,
SRC.Committed,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Country,
null,
null
)
	














