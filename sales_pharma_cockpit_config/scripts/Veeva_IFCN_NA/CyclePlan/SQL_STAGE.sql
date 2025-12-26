create or replace temporary view staging_cycleplan  as  
select
current_timestamp() AS ETLDate,
cast("Veeva_IFCN_NA" AS STRING) AS Source,
a.SourceFile,
concat("Veeva_IFCN_NA_",c.Country,"_",a.CyclePlanSrcId) AS CyclePlanId,
a.CyclePlanSrcId,
concat("Veeva_IFCN_NA_",c.Country,"_",a.CycleSrcId) AS CycleId,
a.CycleSrcId,
c.Country,
concat("Veeva_IFCN_NA_",c.Country,"_",st.SalesTerritorySrcId) AS SalesTerritoryId,
st.SalesTerritorySrcId,
IsDeleted,
StartDate,
EndDate,
Status,
cast(DaysTotal AS double) AS DaysTotal,
cast(DaysRemaining AS double) AS DaysRemaining,
cast(PercentCycleCompleted AS double) AS PercentCycleCompleted,
ChannelInteractionStatus,
cast(ChannelInteractionsGoal AS double) AS ChannelInteractionsGoal,
cast(ChannelInteractionsEarned AS double) AS ChannelInteractionsEarned,
cast(ChannelInteractionAttainment AS double) AS ChannelInteractionAttainment,
cast(ProductInteractionsGoal AS double) AS ProductInteractionsGoal,
cast(ProductInteractionsEarned AS double) AS ProductInteractionsEarned,
cast(ProductInteractionAttainment AS double) AS ProductInteractionAttainment,
ProductInteractionStatus,
CreatedDate,
LastModifiedDate,
concat("Veeva_IFCN_NA_",c.Country,"_",a.SalesRepSrcId) AS SalesRepId,
a.SalesRepSrcId,
cast(ActualCalls AS double) AS ActualCalls,
cast(TargetedCalls AS double) AS TargetedCalls,
cast(TotalTargets AS double) AS TotalTargets
FROM dedup_cycleplan a Left Join
(

Select Country,Source, CycleSrcId from $environment.sales_pharma_cockpit_gold.mart_Cycle 
Where Source = 'Veeva_IFCN_NA' 
) c
on a.CycleSrcId = c.CycleSrcId

LEFT JOIN (SELECT distinct territoryname, SalesTerritorySrcId FROM $environment.sales_pharma_cockpit_gold.mart_salesterritoryhistory_2 where source = 'Veeva_IFCN_NA' and country in $countries) AS st
ON a.SalesTerritorySrcId = st.territoryname

Where  c.Country in $countries and c.Source = 'Veeva_IFCN_NA' 

