create or replace temporary view staging_cycleplantarget  as  
select
current_timestamp() AS ETLDate,
cast('Veeva_IFCN_NA' AS STRING) AS Source,
SourceFile,
concat("Veeva_IFCN_NA_",c.Country,"_",a.CyclePlanTargetSrcId) AS CyclePlanTargetId,
a.CyclePlanTargetSrcId,
concat("Veeva_IFCN_NA_",c.Country,"_",a.CyclePlanSrcId) AS CyclePlanId,
a.CyclePlanSrcId,
concat("Veeva_IFCN_NA_",c.Country,"_",ExecAccountSrcId) AS ExecAccountId,
ExecAccountSrcId,
IsDeleted,
c.Country,
Status,
Segmentation_LOV,
Address,
cast(ChannelInteractionsMax AS double) AS ChannelInteractionsMax,
cast(ChannelInteractionsGoal AS double) AS ChannelInteractionsGoal,
cast(ChannelInteractionsEarned AS double) AS ChannelInteractionsEarned,
cast(ChannelInteractionsRemaining AS double) AS ChannelInteractionsRemaining,
cast(ChannelInteractionsActual AS double) AS ChannelInteractionsActual,
cast(ChannelAttainment AS double) AS ChannelAttainment,
ChannelStatus,
cast(ProductInteractionsGoal AS double) AS ProductInteractionsGoal,
cast(ProductInteractionsEarned AS double) AS ProductInteractionsEarned,
cast(ProductAttainment AS double) AS ProductAttainment,
ProductStatus,
CreatedDate,
LastModifiedDate,
cast(null as string) as Segmentation
FROM dedup_cycleplantarget a Left Join
(

Select Country,Source, CyclePlanSrcId from $environment.sales_pharma_cockpit_gold.mart_CyclePlan 
Where Source = 'Veeva_IFCN_NA' 
) c
on a.CyclePlanSrcId = c.CyclePlanSrcId
Where  c.Country in $countries and c.Source = 'Veeva_IFCN_NA' 