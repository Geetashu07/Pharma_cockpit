create or replace temporary view dedup_cycleChannel AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename,
Id,
IsDeleted,
Name,
Cycle_vod__c,
Channel_Criteria_vod__c,
Channel_Label_vod__c,
Channel_Object_vod__c,
Channel_Weight_vod__c,
External_Id_vod__c,
VExternal_Id_vod__c,
CreatedDate,
LastModifiedDate 
FROM LAND_cycleChannel
) 

WHERE ROWNUM =1;


create or replace temporary view dedup_cycleChannel AS

(


Select ROWNUM,
Source_Filename,
Id,
IsDeleted,
Name,
Cycle_vod__c, 
Channel_Criteria_vod__c,
ChannelCritera_MAP["Call2_vod__c.Status_vod__c"] AS Status,
Channel_Label_vod__c,
Channel_Object_vod__c,
Channel_Weight_vod__c,
External_Id_vod__c,
VExternal_Id_vod__c,
CreatedDate,
LastModifiedDate 

from 
(
Select 
ROWNUM,
Source_Filename,
Id,
IsDeleted,
Name,
Cycle_vod__c,
Channel_Criteria_vod__c,
str_to_map(Channel_Criteria_vod__c, ';;;', ':::eq:::') as ChannelCritera_MAP,
Channel_Label_vod__c,
Channel_Object_vod__c,
Channel_Weight_vod__c,
External_Id_vod__c,
VExternal_Id_vod__c,
CreatedDate,
LastModifiedDate 
FROM dedup_cycleChannel
)

)



