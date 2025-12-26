create or replace temporary view dedup_multichannel AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC, date_inserted desc) as ROWNUM,
Id as MultiChannelSrcId,
OwnerId as SalesRepSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
Account_vod__c as ExecAccountSrcId,
Call_vod__c as CallSrcId,
Client_Name_vod__c as ClientName,
Client_OS_vod__c as ClientOS,
Client_Type_vod__c as ClientType,
Country_vod__c as Country,
Device_vod__c as DeviceType,
Start_DateTime_vod__c as StartDate,
Total_Duration_vod__c as TotalDuration,
Territory_vod__c as TerritoryName,
CLM_Location_Latitude_vod__c as CLMLatitude,
CLM_Location_Longitude_vod__c as CLMLongitude,
CLM_Location_Services_Status_vod__c as CLMLocationServices,
Product_mjn__c as ExecProductSrcId,
PITCHER_Action__c as PitcherAction,
PITCHER_Activity_Channel__c as PitcherActivityChannel,
PITCHER_Message_Template_Used__c as MessageTemplateUsed,
PITCHER_Customer_Channel_Used__c as PitcherCustomerChannelUsed,
Sent_Message_vod__c as SentMessageSrcId,
RecordTypeId,
'Medical' as LineOfBusiness,--We are hard coding value because all accounts from this source are medical
VExternal_Id_vod__c as VExternalId,
Source_Filename as SourceFile
FROM LAND_multichannel 
) as x
WHERE ROWNUM = 1