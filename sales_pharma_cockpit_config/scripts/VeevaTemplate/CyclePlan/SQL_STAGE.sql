create or replace temporary view staging_cycleplan  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
concat("Veeva_",Country,"_",CyclePlanSrcId) AS CyclePlanId,
CyclePlanSrcId,
concat("Veeva_",Country,"_",CycleSrcId) AS CycleId,
CycleSrcId,
Country,
concat("Veeva_",Country,"_",st.SalesTerritorySrcId) AS SalesTerritoryId,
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
concat("Veeva_",Country,"_",SalesRepSrcId) AS SalesRepId,
SalesRepSrcId,
cast(ActualCalls AS double) AS ActualCalls,
cast(TargetedCalls AS double) AS TargetedCalls,
cast(TotalTargets AS double) AS TotalTargets,
ExternalId
FROM dedup_cycleplan
LEFT JOIN 
(SELECT  territoryname, SalesTerritorySrcId, ROW_NUMBER() OVER (PARTITION BY TerritoryName ORDER BY startDate DESC) AS RN
FROM $environment.sales_pharma_cockpit_gold.mart_salesterritory_2 
where source = 'Veeva' 
and country in $countries) AS st
ON dedup_cycleplan.SalesTerritorySrcId = st.territoryname
AND RN=1
where Country in $countries