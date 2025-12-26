create or replace temporary view staging_eventattendee as    
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
EventAttendeeSrcId,
EventSrcId,
Currency,
CreatedDate,
LastModifiedDate,
IsDeleted,
ExecAccountSrcId,
AttendeeName,
AttendeeType,
Organisation,
SignatureDate,
cast(case when IsSigned is null then 0 else 1  end as BOOLEAN) AS IsSigned ,
Signee,
Status,
MealPreference,
Specialty,
cast(round(cast(NumofAttended3rdInternationEvents as DOUBLE),2) as integer) as NumofAttended3rdInternationEvents,
cast(round(cast(NumofAttended3rdpartyLocalEvents as DOUBLE),2) as integer) as NumofAttended3rdpartyLocalEvents,
cast(round(cast(NumofAttendedLocalEvents as DOUBLE),2) as integer) as NumofAttendedLocalEvents,
cast(round(cast(NumofHospitalityEvents as DOUBLE),2) as integer) as NumofHospitalityEvents
-- AttendanceType
FROM dedup_eventattendee 