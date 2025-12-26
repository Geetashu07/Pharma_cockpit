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
Country_Code__c,
CreatedDate,
LastModifiedDate 
FROM LAND_cycleChannel
) 

WHERE ROWNUM =1