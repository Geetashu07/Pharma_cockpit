

create or replace temporary view staging_us_cycleplan_2
as
select * FROM 
(
Select a.*,

TargetedCalls AS ChannelInteractionsGoal,
NULL as ProductInteractionsGoal,
NULL as ProductInteractionsEarned,
NULL as ProductInteractionAttainment
FROM
staging_us_cycleplan as a 

)
;



MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlan as TRG
USING 
staging_us_cycleplan_2
AS SRC
ON TRG.CyclePlanSrcId= SRC.CyclePlanSrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in ('US') and TRG.Country = SRC.Country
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
-- UserTerritoryId= SRC.UserTerritoryId,
DQ=NULL,
DQR=NULL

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
-- UserTerritoryId,
DQ,
DQR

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
-- SRC.UserTerritoryId,
NULL,
NULL
)
	
;



create or replace temporary view us_cycleplantarget AS
select
current_timestamp() AS ETLDate,
cast('Veeva_IFCN_NA' AS STRING) AS Source,
SourceFile,
concat("Veeva_IFCN_NA_",a.Country,"_",t.CyclePlanTargetSrcId) AS CyclePlanTargetId,
t.CyclePlanTargetSrcId,
concat("Veeva_IFCN_NA_",a.Country,"_",t.CyclePlanSrcId) AS CyclePlanId,
t.CyclePlanSrcId,
concat("Veeva_IFCN_NA_",a.Country,"_",t.ExecAccountSrcId) AS ExecAccountId,
t.ExecAccountSrcId,
t.IsDeleted,
a.Country,
t.Status,
t.Segmentation_LOV,
t.Address,
NULL AS ChannelInteractionsMax,
t.Planned_Calls_vod__c AS ChannelInteractionsGoal,
NULL AS ChannelInteractionsEarned,
t.Remaining_vod__c AS ChannelInteractionsRemaining,
t.Actual_Calls_vod__c  AS ChannelInteractionsActual,
NULL AS ChannelAttainment,
NULL ChannelStatus,
--cast(d.ProductInteractionsGoal AS double) AS ProductInteractionsGoal,
--cast(d.ProductInteractionsEarned AS double) AS ProductInteractionsEarned,
--cast(d.ProductInteractionAttainment AS double) AS ProductAttainment,
NULL AS ProductInteractionsGoal,
NULL AS ProductInteractionsEarned,
NULL AS ProductAttainment,
NULL AS ProductStatus,
t.CreatedDate,
t.LastModifiedDate,
cast(null as string) as Segmentation
FROM staging_us_cycleplantarget t
--LEFT JOIN staging_us_CyclePlanDetail d on t.CyclePlanTargetSrcId = d.Cycle_Plan_Target_vod__c
LEFT JOIN staging_us_cycleplan a on a.CyclePlanSrcId = t.CyclePlanSrcId
Where t.Source = 'Veeva_IFCN_NA' and  a.Country in ('US');




MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlanTarget as TRG
USING 
us_cycleplantarget
AS SRC
ON TRG.CyclePlanTargetSrcId= SRC.CyclePlanTargetSrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in ('US') and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CyclePlanTargetId=SRC.CyclePlanTargetId,
CyclePlanTargetSrcId=SRC.CyclePlanTargetSrcId,
CyclePlanId=SRC.CyclePlanId,
CyclePlanSrcId=SRC.CyclePlanSrcId,
ExecAccountId=SRC.ExecAccountId,
ExecAccountSrcId=SRC.ExecAccountSrcId,
IsDeleted=SRC.IsDeleted,
Country=SRC.Country,
Status=SRC.Status,
Segmentation_LOV=SRC.Segmentation_LOV,
Segmentation=SRC.Segmentation,
Address=SRC.Address,
ChannelInteractionsMax=SRC.ChannelInteractionsMax,
ChannelInteractionsGoal=SRC.ChannelInteractionsGoal,
ChannelInteractionsEarned=SRC.ChannelInteractionsEarned,
ChannelInteractionsRemaining=SRC.ChannelInteractionsRemaining,
ChannelInteractionsActual=SRC.ChannelInteractionsActual,
ChannelAttainment=SRC.ChannelAttainment,
ChannelStatus=SRC.ChannelStatus,
ProductInteractionsGoal=SRC.ProductInteractionsGoal,
ProductInteractionsEarned=SRC.ProductInteractionsEarned,
ProductAttainment=SRC.ProductAttainment,
ProductStatus=SRC.ProductStatus,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
DQ=NULL,
DQR=NULL

WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CyclePlanTargetId,
CyclePlanTargetSrcId,
CyclePlanId,
CyclePlanSrcId,
ExecAccountId,
ExecAccountSrcId,
IsDeleted,
Country,
Status,
Segmentation_LOV,
Segmentation,
Address,
ChannelInteractionsMax,
ChannelInteractionsGoal,
ChannelInteractionsEarned,
ChannelInteractionsRemaining,
ChannelInteractionsActual,
ChannelAttainment,
ChannelStatus,
ProductInteractionsGoal,
ProductInteractionsEarned,
ProductAttainment,
ProductStatus,
CreatedDate,
LastModifiedDate,
DQ,
DQR
)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CyclePlanTargetId,
SRC.CyclePlanTargetSrcId,
SRC.CyclePlanId,
SRC.CyclePlanSrcId,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.IsDeleted,
SRC.Country,
SRC.Status,
SRC.Segmentation_LOV,
SRC.Segmentation,
SRC.Address,
SRC.ChannelInteractionsMax,
SRC.ChannelInteractionsGoal,
SRC.ChannelInteractionsEarned,
SRC.ChannelInteractionsRemaining,
SRC.ChannelInteractionsActual,
SRC.ChannelAttainment,
SRC.ChannelStatus,
SRC.ProductInteractionsGoal,
SRC.ProductInteractionsEarned,
SRC.ProductAttainment,
SRC.ProductStatus,
SRC.CreatedDate,
SRC.LastModifiedDate,
null,
null
);


create or replace temporary view staging_us_cycle  as  
select
current_timestamp() AS ETLDate,
cast('Veeva_IFCN_NA' AS STRING) AS Source,
'ETL Generated record' AS SourceFile,
CycleSrcId, 
'US' AS Country,
CycleSrcId AS CycleId,
IsDeleted as IsDeleted,
NULL as SalesRepSrcId,
CycleSrcId AS CycleName, 
NULL CycleDescription,
null as Channel,
'Medical' AS Channel_LOV,
Status,
Status AS Status_LOV,
NULL AS ExternalId,
StartDate,
EndDate,
NULL AS OverReachedThreshold,
NULL AS UnderReachedThreshold,
'Unknown' as DataQuality,
null as DQReason,
null as CreatedDate,
null as LastModifiedDate,
cast(null as integer) as DQ,
cast(null as Array<string>) as DQR

FROM 
(
select to_Date(StartDate) AS StartDate , 
        to_Date(EndDate) AS EndDate, 
        concat("Veeva_IFCN_NA_",'US_',to_Date(StartDate),'_',to_Date(EndDate)) AS CycleSrcId,
        IsDeleted,
        CASE 
        WHEN (to_Date(EndDate) > to_date(current_timestamp())) THEN 'In_Progress_vod'
        WHEN (to_Date(EndDate) < to_date(current_timestamp())) THEN 'Completed_vod' 
        WHEN (to_Date(StartDate) > to_date(current_timestamp())) THEN 'Planned_vod'
        END AS Status, Count(*)
from staging_us_cycleplan
Group by StartDate,EndDate,IsDeleted
)
;



MERGE INTO $environment.sales_pharma_cockpit_gold.mart_cycle as TRG
USING 
( 

Select a.*
From
staging_us_cycle a
)
AS SRC
ON TRG.CycleSrcId= SRC.CycleSrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in ('US') and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CycleId=SRC.CycleId,
CycleSrcId=SRC.CycleSrcId,
IsDeleted=SRC.IsDeleted,
CycleName=SRC.CycleName,
CycleDescription=SRC.CycleDescription,
Country=SRC.Country,
Channel=SRC.Channel,
Channel_LOV=SRC.Channel_LOV,
Status=SRC.Status,
Status_LOV=SRC.Status_LOV,
ExternalId=SRC.ExternalId,
StartDate=SRC.StartDate,
EndDate=SRC.EndDate,
OverReachedThreshold=SRC.OverReachedThreshold,
UnderReachedThreshold=SRC.UnderReachedThreshold,
DQ = SRC.DQ,
DQR =SRC.DQR,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate


WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CycleId,
CycleSrcId,
IsDeleted,
CycleName,
CycleDescription,
Country,
Channel,
Channel_LOV,
Status,
Status_LOV,
ExternalId,
StartDate,
EndDate,
OverReachedThreshold,
UnderReachedThreshold,
DQ,
DQR,
CreatedDate,
LastModifiedDate

)
VALUES
    (
	SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CycleId,
SRC.CycleSrcId,
SRC.IsDeleted,
SRC.CycleName,
SRC.CycleDescription,
SRC.Country,
SRC.Channel,
SRC.Channel_LOV,
SRC.Status,
SRC.Status_LOV,
SRC.ExternalId,
SRC.StartDate,
SRC.EndDate,
SRC.OverReachedThreshold,
SRC.UnderReachedThreshold,
SRC.DQ,
SRC.DQR,
SRC.CreatedDate,
SRC.LastModifiedDate
)
