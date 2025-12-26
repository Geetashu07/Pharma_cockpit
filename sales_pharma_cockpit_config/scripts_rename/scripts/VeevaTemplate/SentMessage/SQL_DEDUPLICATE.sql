create or replace temp view dedup_SentMessage
as
SELECT * FROM (
select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as SentMessageSrcId,
OwnerId as SalesRepSrcId,
IsDeleted as IsDeleted,
RecordTypeId as RecordTypeId,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
Account_vod__c as ExecAccountSrcId,
Capture_Datetime_vod__c as CaptureDate,
Content_Type_vod__c as ContentTypeSrcId,
Content_vod__c as MultiChannelContentSrcId ,
Delivered_Datetime_vod__c as DeliveredDate,
Last_Open_Datetime_vod__c as LastOpenDate,
Opened_vod__c as OpenFlag,
Product_vod__c as ExecProductSrcId,
Sent_Datetime_vod__c as SentDate,
Status_vod__c as Status,
Template_vod__c as ApprovedDocumentSrcId,
Total_Duration_vod__c as TotalDuration,
Total_Interacts_With_Content_vod__c as TotalClickThrough,
Pitcher_Message__c as PitcherMessage,
Pitcher_Status__c as PitcherStatus,
Pitcher_Message_Id__c as PitcherMessageId,
Source_Filename as SourceFile

from $land_table
)
WHERE rownum = 1