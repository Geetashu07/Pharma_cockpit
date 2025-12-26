MERGE INTO $environment.sales_pharma_cockpit_gold.mart_eventbudget as TRG
USING 
(SELECT s.*,concat("Veeva_",e.Country,"_",s.EventBudgetSrcId) AS EventBudgetId,concat("Veeva_",e.Country,"_",s.EventSrcId ) AS EventId ,e.Country from 
staging_eventbudget as s join $environment.sales_pharma_cockpit_gold.mart_Event as e on s.EventSrcId=e.EventSrcId and e.Source = 'Veeva' and e.Country in $countries
) AS SRC
ON TRG.EventBudgetSrcId = SRC.EventBudgetSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
    ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
EventBudgetId=SRC.EventBudgetId,
EventBudgetSrcId=SRC.EventBudgetSrcId,
IsDeleted=SRC.IsDeleted,
EventId =SRC.EventId ,
EventSrcId =SRC.EventSrcId ,
Currency=SRC.Currency,
BudgetName=SRC.BudgetName,
Budget=SRC.Budget,
Estimate=SRC.Estimate,
Committed=SRC.Committed,
EstimatedRemaining=SRC.EstimatedRemaining,
Actual=SRC.Actual,
EventCanceled=SRC.EventCanceled,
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
EventBudgetId,
EventBudgetSrcId,
IsDeleted,
EventId ,
EventSrcId ,
Currency,
BudgetName,
Budget,
Estimate,
Committed,
EstimatedRemaining,
Actual,
EventCanceled,
CreatedDate,
LastModifiedDate,
Country,
DQ,
DQR


)
VALUES
    (SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.EventBudgetId,
SRC.EventBudgetSrcId,
SRC.IsDeleted,
SRC.EventId ,
SRC.EventSrcId ,
SRC.Currency,
SRC.BudgetName,
SRC.Budget,
SRC.Estimate,
SRC.Committed,
SRC.EstimatedRemaining,
SRC.Actual,
SRC.EventCanceled,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Country,
null,
null

)
	














