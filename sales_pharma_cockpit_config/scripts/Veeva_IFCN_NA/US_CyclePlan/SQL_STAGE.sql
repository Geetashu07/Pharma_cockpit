create or replace temporary view staging_us_cycleplan  as  
select
current_timestamp() AS ETLDate,
cast('Veeva_IFCN_NA' AS STRING) AS Source,
SourceFile,
concat("Veeva_IFCN_NA_",Geo_mjn__c,"_",Id) AS CyclePlanId,
Id AS CyclePlanSrcId,
concat("Veeva_IFCN_NA_",'US_',to_Date(Start_Date_vod__c),'_',to_Date(End_Date_vod__c)) AS CycleId,
concat("Veeva_IFCN_NA_",'US_',to_Date(Start_Date_vod__c),'_',to_Date(End_Date_vod__c))  AS CycleSrcId,
Geo_mjn__c AS Country,
concat("Veeva_IFCN_NA_",Geo_mjn__c,"_",st.SalesTerritorySrcId) AS SalesTerritoryId,
st.SalesTerritorySrcId AS SalesTerritorySrcId,
IsDeleted,
Start_Date_vod__c AS StartDate,
End_Date_vod__c AS EndDate,
Status_vod__c AS Status,
cast(NULL AS double) AS DaysTotal,
cast(NULL AS double) AS DaysRemaining,
cast(Attainment_vod__c AS double) AS PercentCycleCompleted,
NULL AS ChannelInteractionStatus,
cast(Actual_Calls_vod__c AS double) AS ChannelInteractionsEarned,
NULL AS ChannelInteractionAttainment,

NULL  AS ProductInteractionStatus,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,

concat("Veeva_IFCN_NA_",Geo_mjn__c,"_",OwnerId) AS SalesRepId,
OwnerId AS SalesRepSrcId,
cast(Actual_Calls_vod__c AS double) AS ActualCalls,
cast(Planned_Calls_vod__c AS double) AS TargetedCalls,
cast(NULL AS double) AS TotalTargets


FROM dedup_us_CyclePlan 
LEFT JOIN ( select * from (
    SELECT territoryname, SalesTerritorySrcId, row_number() OVER (PARTITION BY (SalesTerritorySrcId) ORDER BY ETLDate DESC ) as ROWNUM 
    FROM $environment.sales_pharma_cockpit_gold.mart_salesterritory_2 where source = 'Veeva_IFCN_NA' and 
         IsCurrent = 'true' and
         country in $countries) where ROWNUM = 1) AS st
ON dedup_us_CyclePlan.Territory_vod__c = st.territoryname
where Geo_mjn__c in $countries
