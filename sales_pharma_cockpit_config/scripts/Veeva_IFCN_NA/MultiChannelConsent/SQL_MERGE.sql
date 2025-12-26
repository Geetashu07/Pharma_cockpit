MERGE INTO $environment.sales_pharma_cockpit_gold.mart_multichannelconsent as TRG
USING 
(Select 
s.MultiChannelConsentSrcId
,concat("Veeva_IFCN_NA_",coalesce(ea.country, p.country),"_",s.MultiChannelConsentSrcId) as MultiChannelConsentId
,s.ExecAccountSrcId
,concat("Veeva_IFCN_NA_",coalesce(ea.country, p.country),"_",s.ExecAccountSrcId) as ExecAccountId
,s.DetailGroupSrcId
,concat("Veeva_IFCN_NA_",coalesce(ea.country, p.country),"_",s.DetailGroupSrcId) as DetailGroupId
,s.IsDeleted
,s.OptType
,s.OptOutEventType
,s.OptExpirationDate
,s.OptExpirationDateKey
,s.CaptureDate
,s.CaptureDateKey
,s.ChannelValue
,s.SubChannel
,s.SignatureDate
,s.SignatureDateKey
,s.SignatureId
,s.CreatedDate
,s.LastModifiedDate
,s.Source
,s.ETLDate
,s.SourceFile
,cast(NULL as string) as DQ
,cast(NULL as string) as DQR
,r.Name as ChannelSource_LOV
,NULL AS ChannelSource
,coalesce(ea.country, p.country) as country
from staging_multichannelconsent as s 
left join staging_recordtype  r on s.RecordTypeId = r.Id   
Left join
(Select distinct ExecAccountSrcId , Country 
  from $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2 
  where source = 'Veeva_IFCN_NA' and Country in  $countries ) ea
 on s.ExecAccountSrcId = ea.ExecAccountSrcId 
left join 
(Select distinct PersonSrcId , Country 
  from $environment.sales_pharma_cockpit_gold.mart_PersonHistory 
  where source = 'Veeva_IFCN_NA' and Country in  $countries ) p
 on s.ExecAccountSrcId = p.PersonSrcId
 where coalesce(ea.country, p.country) in $countries

) as SRC
ON TRG.MultiChannelConsentSrcId = SRC.MultiChannelConsentSrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED  THEN
UPDATE SET
MultiChannelConsentId=SRC.MultiChannelConsentId,
MultiChannelConsentSrcId=SRC.MultiChannelConsentSrcId,
ExecAccountSrcId=SRC.ExecAccountSrcId,
ExecAccountId=SRC.ExecAccountId,
DetailGroupSrcId=SRC.DetailGroupSrcId,
DetailGroupId=SRC.DetailGroupId,
IsDeleted=SRC.IsDeleted,
OptType=SRC.OptType,
OptOutEventType=SRC.OptOutEventType,
OptExpirationDate=SRC.OptExpirationDate,
OptExpirationDateKey=SRC.OptExpirationDateKey,
CaptureDate=SRC.CaptureDate,
CaptureDateKey=SRC.CaptureDateKey,
ChannelValue=SRC.ChannelValue,
SubChannel=SRC.SubChannel,
SignatureDate=SRC.SignatureDate,
SignatureDateKey=SRC.SignatureDateKey,
SignatureId=SRC.SignatureId,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Source=SRC.Source,
ETLDate=SRC.ETLDate,
SourceFile=SRC.SourceFile,
Country=SRC.Country,
ChannelSource_LOV=SRC.ChannelSource_LOV,
ChannelSource=SRC.ChannelSource,
DQ=NULL,
DQR=NULL



WHEN NOT MATCHED
THEN INSERT (
MultiChannelConsentId,
MultiChannelConsentSrcId,
ExecAccountSrcId,
ExecAccountId,
DetailGroupSrcId,
DetailGroupId,
IsDeleted,
OptType,
OptOutEventType,
OptExpirationDate,
OptExpirationDateKey,
CaptureDate,
CaptureDateKey,
ChannelValue,
SubChannel,
SignatureDate,
SignatureDateKey,
SignatureId,
CreatedDate,
LastModifiedDate,
Source,
ETLDate,
SourceFile,
Country,
ChannelSource_LOV,
ChannelSource,
DQ,
DQR
)
VALUES
(
SRC.MultiChannelConsentId,
SRC.MultiChannelConsentSrcId,
SRC.ExecAccountSrcId,
SRC.ExecAccountId,
SRC.DetailGroupSrcId,
SRC.DetailGroupId,
SRC.IsDeleted,
SRC.OptType,
SRC.OptOutEventType,
SRC.OptExpirationDate,
SRC.OptExpirationDateKey,
SRC.CaptureDate,
SRC.CaptureDateKey,
SRC.ChannelValue,
SRC.SubChannel,
SRC.SignatureDate,
SRC.SignatureDateKey,
SRC.SignatureId,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Source,
SRC.ETLDate,
SRC.SourceFile,
SRC.Country,
SRC.ChannelSource_LOV,
SRC.ChannelSource,
null,
null
)