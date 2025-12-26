MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlan as TRG
USING 
staging_cycleplan
AS SRC
ON TRG.CyclePlanSrcId= SRC.CyclePlanSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CyclePlanId=SRC.CyclePlanId,
CyclePlanSrcId=SRC.CyclePlanSrcId,
CycleId=SRC.CycleId,
CycleSrcId=SRC.CycleSrcId,
Country=SRC.Country,
SalesTerritoryId=SRC.SalesTerritoryId,
SalesTerritorySrcId=SRC.SalesTerritorySrcId,
IsDeleted=SRC.IsDeleted,
StartDate=SRC.StartDate,
EndDate=SRC.EndDate,
Status=SRC.Status,
DaysTotal=SRC.DaysTotal,
DaysRemaining=SRC.DaysRemaining,
PercentCycleCompleted=SRC.PercentCycleCompleted,
ChannelInteractionStatus=SRC.ChannelInteractionStatus,
ChannelInteractionsGoal=SRC.ChannelInteractionsGoal,
ChannelInteractionsEarned=SRC.ChannelInteractionsEarned,
ChannelInteractionAttainment=SRC.ChannelInteractionAttainment,
ProductInteractionsGoal=SRC.ProductInteractionsGoal,
ProductInteractionsEarned=SRC.ProductInteractionsEarned,
ProductInteractionAttainment=SRC.ProductInteractionAttainment,
ProductInteractionStatus=SRC.ProductInteractionStatus,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
SalesRepId=SRC.SalesRepId,
SalesRepSrcId=SRC.SalesRepSrcId,
ActualCalls=SRC.ActualCalls,
TargetedCalls=SRC.TargetedCalls,
TotalTargets=SRC.TotalTargets,
DQ=NULL,
DQR=NULL,
ExternalId= SRC.ExternalId

WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CyclePlanId,
CyclePlanSrcId,
CycleId,
CycleSrcId,
Country,
SalesTerritoryId,
SalesTerritorySrcId,
IsDeleted,
StartDate,
EndDate,
Status,
DaysTotal,
DaysRemaining,
PercentCycleCompleted,
ChannelInteractionStatus,
ChannelInteractionsGoal,
ChannelInteractionsEarned,
ChannelInteractionAttainment,
ProductInteractionsGoal,
ProductInteractionsEarned,
ProductInteractionAttainment,
ProductInteractionStatus,
CreatedDate,
LastModifiedDate,
SalesRepId,
SalesRepSrcId,
ActualCalls,
TargetedCalls,
TotalTargets,
DQ,
DQR,
ExternalId

)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CyclePlanId,
SRC.CyclePlanSrcId,
SRC.CycleId,
SRC.CycleSrcId,
SRC.Country,
SRC.SalesTerritoryId,
SRC.SalesTerritorySrcId,
SRC.IsDeleted,
SRC.StartDate,
SRC.EndDate,
SRC.Status,
SRC.DaysTotal,
SRC.DaysRemaining,
SRC.PercentCycleCompleted,
SRC.ChannelInteractionStatus,
SRC.ChannelInteractionsGoal,
SRC.ChannelInteractionsEarned,
SRC.ChannelInteractionAttainment,
SRC.ProductInteractionsGoal,
SRC.ProductInteractionsEarned,
SRC.ProductInteractionAttainment,
SRC.ProductInteractionStatus,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.ActualCalls,
SRC.TargetedCalls,
SRC.TotalTargets,
NULL,
NULL,
SRC.ExternalId
)
	














