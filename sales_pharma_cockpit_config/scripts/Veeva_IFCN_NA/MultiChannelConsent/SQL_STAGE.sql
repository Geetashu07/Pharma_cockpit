create or replace temporary view staging_multichannelconsent as    
select   
MultiChannelConsentSrcId,
ExecAccountSrcId,
RecordTypeId,
DetailGroupSrcId,
IsDeleted,
OptType,
OptOutEventType,
date_format(cast(OptExpirationDate as TIMESTAMP), 'yyyy-MM-dd') AS OptExpirationDate,
date_format(cast(OptExpirationDate as TIMESTAMP), 'yyyyMMdd') AS OptExpirationDateKey,
date_format(cast(CaptureDate as TIMESTAMP), 'yyyy-MM-dd') AS CaptureDate,
date_format(cast(CaptureDate as TIMESTAMP), 'yyyyMMdd') AS CaptureDateKey,
ChannelValue,
SubChannel,
--ChannelSource_LOV,
--cast(null as STRING) as ChannelSource, 
date_format(cast(SignatureDate as TIMESTAMP), 'yyyy-MM-dd') AS SignatureDate,
date_format(cast(SignatureDate as TIMESTAMP), 'yyyyMMdd') AS SignatureDateKey,
SignatureId,
CreatedDate,
LastModifiedDate,
cast("Veeva_IFCN_NA" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile


FROM dedup_multichannelconsent


