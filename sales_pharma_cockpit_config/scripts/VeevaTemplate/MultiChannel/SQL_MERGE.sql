create or replace temporary view temp_multichannel as
Select a.*,r.name as RecordType_LOV
from
staging_multichannel as a
left join  staging_recordtype  r on a.RecordTypeId = r.Id
;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_multichannel as TRG
USING temp_multichannel as SRC
    ON TRG.MultiChannelSrcId = SRC.MultiChannelSrcId 
    and TRG.Source='$source'
    and TRG.Country in $countries
    and TRG.Country = SRC.Country
WHEN MATCHED  THEN
UPDATE SET
MultiChannelId = SRC.MultiChannelId,
MultiChannelSrcId = SRC.MultiChannelSrcId,
SalesRepId = SRC.SalesRepId,
SalesRepSrcId = SRC.SalesRepSrcId,
IsDeleted = SRC.IsDeleted,
CreatedDate = SRC.CreatedDate,
LastModifiedDate = SRC.LastModifiedDate,
ExecAccountId = SRC.ExecAccountId,
ExecAccountSrcId = SRC.ExecAccountSrcId,
CallId = SRC.CallId,
CallSrcId = SRC.CallSrcId,
ClientName = SRC.ClientName,
ClientOS = SRC.ClientOS,
ClientType = SRC.ClientType,
Country = SRC.Country,
DeviceType = SRC.DeviceType,
StartDate = SRC.StartDate,
TotalDuration = SRC.TotalDuration,
CLMLatitude = SRC.CLMLatitude,
CLMLongitude = SRC.CLMLongitude,
CLMLocationServices = SRC.CLMLocationServices,
ExecProductId = SRC.ExecProductId,
ExecProductSrcId = SRC.ExecProductSrcId,
PitcherAction = SRC.PitcherAction,
PitcherActivityChannel = SRC.PitcherActivityChannel,
MessageTemplateUsed = SRC.MessageTemplateUsed,
PitcherCustomerChannelUsed = SRC.PitcherCustomerChannelUsed,
SentMessageId = SRC.SentMessageId,
SentMessageSrcId = SRC.SentMessageSrcId,
RecordType = NULL,
RecordType_LOV = SRC.RecordType_LOV,
LineOfBusiness = SRC.LineOfBusiness,
VExternalId = SRC.VExternalId,
SourceFile = SRC.SourceFile,
ETLDate = SRC.ETLDate,
Source = SRC.Source,
DQ = NULL,
DQR = NULL



WHEN NOT MATCHED
THEN INSERT (
MultiChannelId,
MultiChannelSrcId,
SalesRepId,
SalesRepSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
ExecAccountId,
ExecAccountSrcId,
CallId,
CallSrcId,
ClientName,
ClientOS,
ClientType,
Country,
DeviceType,
StartDate,
TotalDuration,
CLMLatitude,
CLMLongitude,
CLMLocationServices,
ExecProductId,
ExecProductSrcId,
PitcherAction,
PitcherActivityChannel,
MessageTemplateUsed,
PitcherCustomerChannelUsed,
SentMessageId,
SentMessageSrcId,
RecordType,
RecordType_LOV,
LineOfBusiness,
VExternalId,
SourceFile,
ETLDate,
Source,
DQ,
DQR
)
VALUES
(
SRC.MultiChannelId,
SRC.MultiChannelSrcId,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.CallId,
SRC.CallSrcId,
SRC.ClientName,
SRC.ClientOS,
SRC.ClientType,
SRC.Country,
SRC.DeviceType,
SRC.StartDate,
SRC.TotalDuration,
SRC.CLMLatitude,
SRC.CLMLongitude,
SRC.CLMLocationServices,
SRC.ExecProductId,
SRC.ExecProductSrcId,
SRC.PitcherAction,
SRC.PitcherActivityChannel,
SRC.MessageTemplateUsed,
SRC.PitcherCustomerChannelUsed,
SRC.SentMessageId,
SRC.SentMessageSrcId,
NULL,
SRC.RecordType_LOV,
SRC.LineOfBusiness,
SRC.VExternalId,
SRC.SourceFile,
SRC.ETLDate,
SRC.Source,
NULL,
NULL
)