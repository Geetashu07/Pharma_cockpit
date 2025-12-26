create or replace temporary view staging_cycleChannel  as  
select
current_timestamp() AS ETLDate,
cast("Veeva_IFCN_NA" AS STRING) AS Source,
Status,
Source_Filename AS SourceFile,
concat("Veeva_IFCN_NA_",c.Country,"_",Id) AS CycleChannelId,
Id AS CycleChannelSrcId,
IsDeleted AS IsDeleted,
Name AS CycleChannelName,
concat("Veeva_IFCN_NA_",c.Country,"_",Cycle_vod__c) AS CycleId,
Cycle_vod__c AS CycleSrcId,
Channel_Criteria_vod__c AS ChannelCritera,
Channel_Label_vod__c AS ChannelLabel_LOV,
NULL AS ChannelLabel,
Channel_Object_vod__c AS ChannelObject,
Channel_Weight_vod__c AS ChannelWeight,
External_Id_vod__c AS ExternalId,
VExternal_Id_vod__c AS VExternalId,
c.Country AS Country,
CreatedDate,
LastModifiedDate 
FROM dedup_cycleChannel a Left Join
(

Select Country,Source, CycleSrcId from $environment.sales_pharma_cockpit_gold.mart_Cycle 
Where Source = 'Veeva_IFCN_NA' 
) c
on a.Cycle_vod__c = c.CycleSrcId
Where  c.Country in $countries

