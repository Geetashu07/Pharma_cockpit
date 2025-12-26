create or replace temporary view staging_call as    
select   
concat('$source_',Country,'_',CallSrcId) AS CallAttendeeId,
CallSrcId AS CallAttendeeSrcId,
date_format(cast(CallDateKey as TIMESTAMP), 'yyyyMMdd') AS CallDateKey,
concat('$source_',Country,'_',ExecAccountSrcId) AS ExecAccountId,
ExecAccountSrcId,
concat('$source_',Country,'_',SalesRepSrcId) AS SalesRepId,
SalesRepSrcId,
concat('$source_',Country,'_',RouteSrcId) AS RouteId,
RouteSrcId,
Country,
cast('$source' as STRING) AS Source,
SourceFile,
IsDeleted,
CreatedDate,
LastModifiedDate,
current_timestamp() AS ETLDate,
concat('$source_',Country,'_',CycleSrcId) AS CycleId,
CycleSrcId,
CallStatus_LOV,
cast(CallDuration as DECIMAL(18,4)) as CallDuration,
Channel_LOV,
RecordTypeId,
EventSubType,
ActivityType,
CallType_LOV,
DetailingSeconds,
cast(round(cast(CallAccompanied as DOUBLE),2) as BOOLEAN) as CallAccompanied,
Purpose,
cast(case when length(IsSigned)>0 then 1 else 0 end as BOOLEAN) as IsSigned,
cast(round(cast(CallWithOrder as DOUBLE),2) as BOOLEAN) as CallWithOrder,
cast(round(cast(CallSampleTaken as DOUBLE),2) as BOOLEAN) as CallSampleTaken,
concat('$source_',Country,'_',ParentcallSrcId) AS ParentCallId,
ParentcallSrcId,
TerritoryName,
cast(NumProductDetailed  as DOUBLE) as NumProductDetailed,
cast(round(cast(IsBlitzCall as DOUBLE),2) as BOOLEAN) as IsBlitzCall,
cast(DaysToClose as DOUBLE) as DaysToClose,
cast(round(cast(IsHCPCall as DOUBLE),2) as BOOLEAN) as IsHCPCall,
cast(round(cast(IsParentCall as DOUBLE),2) as BOOLEAN) as IsParentCall,
NextCallNotes,
NextCallObjectives,
cast(Latitude as DOUBLE) as Latitude,
cast(Longitude as DOUBLE) as Longitude,
cast(round(cast(IsKeyMessage as DOUBLE),2) as BOOLEAN) as IsKeyMessage,
cast(round(cast(IsDetailed as DOUBLE),2) as BOOLEAN) as IsDetailed,
cast(round(cast(IsCLM_LOV as DOUBLE),2) as BOOLEAN) as  IsCLM_LOV,
IsCLM,
cast(round(cast(IsCLMDetail as DOUBLE),2) as BOOLEAN) as  IsCLMDetail,
cast(round(cast(IsSampled  as DOUBLE),2) as BOOLEAN) as  IsSampled, 
cast(NumAttendees as DOUBLE) as NumAttendees ,
AttendeeType,
Address,
EventType,
CallStatus,
Channel,
CallType,
DetailedProducts,
Platform,
IsExternalAttendee
FROM dedup_call 
where Country in $countries













