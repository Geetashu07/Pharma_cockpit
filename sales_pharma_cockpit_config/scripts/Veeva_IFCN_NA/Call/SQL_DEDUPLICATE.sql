create or replace temporary view dedup_call AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,

Id AS CallSrcId,
Call_Date_vod__c AS CallDateKey,
Account_vod__c AS ExecAccountSrcId,
OwnerId AS SalesRepSrcId,
cast(NULL as STRING) AS RouteSrcId,
CASE WHEN User_vod__c IS NULL THEN True ELSE False END AS IsExternalAttendee,
coalesce(t2.Country, t3.country, Concur_Country_mjn__c) AS Country, --Country_Code__c
Source_Filename AS SourceFile,
IsDeleted AS IsDeleted,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
cast(NULL as STRING) AS CycleSrcId,
Status_vod__c AS CallStatus_LOV,
--Duration_vod__c AS CallDuration,
cast(Duration_vod__c as DECIMAL(18,4)) as CallDuration,
'Medical' AS Channel_LOV, --RB_Line_of_Business__c
cast(NULL as STRING) AS EventSubType,
Activity_Type__c AS ActivityType,
Call_Type_vod__c AS CallType_LOV,
cast(NULL as double) AS DetailingSeconds,
NULL AS CallAccompanied, --Coaching_Visit__c 
CASE WHEN coalesce(t2.Country, t3.country, Concur_Country_mjn__c) = 'CA' THEN coalesce(Call_Purpose_mjn__c, Type_of_Call_2_mjn__c) ELSE coalesce(Call_Purpose_mjn__c, Type_of_Call_mjn__c) END AS Purpose,
Signature_vod__c AS IsSigned,
cast(NULL as STRING) AS CallWithOrder,
cast(NULL as STRING) AS CallSampleTaken,
Parent_Call_vod__c  AS ParentCallSrcId,
Territory_vod__c AS TerritoryName,
 NULL AS NumProductDetailed, --RB_Number_Products_Detailed__c
 Detailed_Products_vod__c AS DetailedProducts,
NULL AS IsBlitzCall, --RB_Blitz_Call__c
NULL AS DaysToClose,
NULL AS IsHCPCall, --RB_Is_HCP__c 
Is_Parent_Call_vod__c AS IsParentCall,
 Next_Call_Notes_vod__c AS NextCallObjectives, --Next_Call_Objectives__c
NULL AS NextCallNotes,
 Signature_Location_Longitude_vod__c AS Latitude, --CLM_Location_Latitude_vod__c
 Signature_Location_Latitude_vod__c AS Longitude, --CLM_Location_Longitude_vod__c
zvod_Key_Messages_vod__c AS IsKeyMessage,
zvod_Detailing_vod__c AS IsDetailed,
CLM_vod__c AS IsCLM_LOV,
cast(null as STRING) as IsCLM,
zvod_CLMDetails_vod__c AS IsCLMDetail,
Is_Sampled_Call_vod__c AS IsSampled,
Attendees_vod__c AS NumAttendees,
Attendee_Type_vod__c AS AttendeeType,
Address_vod__c AS Address,
RecordTypeId as RecordTypeId,
Parent_Call_vod__c AS OriginalParentCallId,
CASE WHEN coalesce(t2.Country, t3.country, Concur_Country_mjn__c) = 'CA' THEN Type_of_Interaction_2_mjn__c ELSE Type_of_Interaction_mjn__c END AS Platform,
cast(null as STRING) as EventType,
cast(null as STRING) as CallStatus,
cast(null as STRING) as Channel,
cast(null as STRING) as CallType
FROM LAND_CALL t1
left join 
(select SalesRepSrcId, country from $environment.sales_pharma_cockpit_gold.mart_salesrep_2) t2
on t1.OwnerId = t2.SalesRepSrcId
LEFT JOIN
(select UserTerritorySrcId, Country from $environment.sales_pharma_cockpit_gold.mart_userterritory_2) t3
ON t1.OwnerId = t3.UserTerritorySrcId
) as x

WHERE ROWNUM =1