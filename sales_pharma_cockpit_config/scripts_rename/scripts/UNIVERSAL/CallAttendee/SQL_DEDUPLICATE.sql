CREATE OR REPLACE TEMPORARY VIEW DEDUP_CallAttendee AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(CallAttendeeSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(CallAttendeeSrcId),char(10),''),char(13),'')) as CallAttendeeSrcId,
TRIM(REPLACE(REPLACE(UPPER(ParentCallAttendeeSrcId),char(10),''),char(13),'')) as ParentCallAttendeeSrcId,
ActivityType,
AttendeeType,
CallAccompanied,
TRIM(REPLACE(REPLACE(UPPER(AccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
CallDateKey,
CallDuration,
CallSampleTaken,
CallStatus as CallStatus_LOV,
CallType as CallType_LOV,
CallWithOrder,
Country,
CreatedDate,
TRIM(REPLACE(REPLACE(UPPER(CycleSrcId),char(10),''),char(13),'')) as CycleSrcId,
DetailedProducts,
DetailingType as DetailingType_LOV,
EventSubType,
EventType as EventType_LOV,
IsDeleted,
IsHCPCall,
IsKeyMessage,
IsParentCallAttendee, --IsParentCall=1 represents Call
IsSampled,
IsSigned,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
Latitude,
Longitude,
NumAttendees,
Purpose,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
Source_Filename AS SourceFile,
'Universal' as Source,
current_timestamp() as ETLDate
FROM land_CallAttendee
)
WHERE rowNum =1