create or replace temporary view dedup_eventattendee AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS EventAttendeeSrcId,
Event_vod__c AS EventSrcId,
CurrencyIsoCode AS Currency,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
IsDeleted AS IsDeleted,
Account_vod__c AS ExecAccountSrcId,
Attendee_Name_vod__c AS AttendeeName,
Attendee_Type_vod__c AS AttendeeType,
Organization_vod__c AS Organisation,
Signature_Datetime_vod__c AS SignatureDate,
Signature_vod__c AS IsSigned,
Signee_vod__c AS Signee,
Status_vod__c AS Status,
Meal_Preference_vod__c AS MealPreference,
Specialty__c AS Specialty,
RB_Num_of_attended_3rdInternation_events__c AS NumofAttended3rdInternationEvents,
RB_Num_of_attended_3rdparty_local_events__c AS NumofAttended3rdpartyLocalEvents,
RB_Num_of_attended_local_events__c AS NumofAttendedLocalEvents,
RB_Num_of_Hospitality_Events__c AS NumofHospitalityEvents
-- RB_P0065_Attendance_Type__c AS AttendanceType
FROM LAND_eventattendee
) as x

WHERE ROWNUM =1