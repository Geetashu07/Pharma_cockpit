create or replace temporary view staging_cycleChannel  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
Source_Filename AS SourceFile,
concat("Veeva_",Country_Code__c,"_",Id) AS CycleChannelId,
Id AS CycleChannelSrcId,
IsDeleted AS IsDeleted,
Name AS CycleChannelName,
concat("Veeva_",Country_Code__c,"_",Cycle_vod__c) AS CycleId,
Cycle_vod__c AS CycleSrcId,
Channel_Criteria_vod__c AS ChannelCritera,

Channel_Criteria_vod__c_MAP["Call2_vod__c.RecordTypeId"] AS RecordTypeId,
Channel_Criteria_vod__c_MAP["Call2_vod__c.Status_vod__c"] AS Status,
Channel_Criteria_vod__c_MAP["Call2_vod__c.RB_Blitz_Call__c"] AS BlitzCall,

Channel_Label_vod__c AS ChannelLabel_LOV,
NULL AS ChannelLabel,
Channel_Object_vod__c AS ChannelObject,
Channel_Weight_vod__c AS ChannelWeight,
External_Id_vod__c AS ExternalId,
VExternal_Id_vod__c AS VExternalId,
Country_Code__c AS Country,
CreatedDate,
LastModifiedDate,
NULL AS DQ,
NULL AS DQR
FROM (

SELECT 
 ROWNUM,
Source_Filename,
Id,
IsDeleted,
Name,
Cycle_vod__c,
Channel_Criteria_vod__c,
str_to_map(REPLACE(Channel_Criteria_vod__c,'Call2_vod__c.RB_Blitz_Call__c:::ne:::true','Call2_vod__c.RB_Blitz_Call__c:::eq:::False'), ';;;', ':::eq:::') as Channel_Criteria_vod__c_MAP ,
Channel_Label_vod__c,
Channel_Object_vod__c,
Channel_Weight_vod__c,
External_Id_vod__c,
VExternal_Id_vod__c,
Country_Code__c,
CreatedDate,
LastModifiedDate 
FROM dedup_cycleChannel) 
where Country_Code__c in $countries
