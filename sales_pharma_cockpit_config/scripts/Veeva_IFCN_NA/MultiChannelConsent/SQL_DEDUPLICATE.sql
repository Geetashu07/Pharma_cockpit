create or replace temporary view dedup_multichannelconsent AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id AS MultiChannelConsentSrcId,
Account_vod__c as ExecAccountSrcId,
RecordTypeId,
Detail_Group_vod__c as DetailGroupSrcId,
IsDeleted,
Opt_Type_vod__c as OptType,
Optout_Event_Type_vod__c as OptOutEventType,
Opt_Expiration_Date_vod__c as OptExpirationDate,
Capture_Datetime_vod__c as CaptureDate,
Channel_Value_vod__c as ChannelValue,
--Channel_Source_vod__c as ChannelSource_LOV,
NULL as SubChannel, --Sub_Channel_Key_vod__c
Signature_Datetime_vod__c as SignatureDate,
Signature_ID_vod__c as SignatureId,
CreatedDate,
LastModifiedDate,
Source_Filename as SourceFile
	
FROM LAND_multichannelconsent ) as x
WHERE ROWNUM = 1