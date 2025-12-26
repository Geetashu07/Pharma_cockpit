create or replace temporary view dedup_event AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename as SourceFile,
Id AS EventSrcId,
IsDeleted,
Name AS EventName,
Description_vod__c AS Description,
Location_vod__c AS Location,
Location_Address_vod__c AS LocationAddressLine1,
Location_Address_Line_2_vod__c AS LocationAddressLine2,
City_vod__c AS City,
State_Province_vod__c AS State,
Postal_Code_vod__c AS PostalCode,
 NULL AS EventType_LOV, --MJN_Event_type__c
RecordTypeId,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
Start_Time_vod__c AS EventStartDate,
End_Time_vod__c AS EventEndDate,
Status_vod__c AS Status_LOV,
Invited_Attendees_vod__c AS InvitedAttendees,
Estimated_Attendance_vod__c AS EstimatedAttendance,
Actual_Attendance_vod__c AS ActualAttendance,
Attendees_Requesting_Meals_vod__c AS AttendeesRequestingMeals,
Attendees_With_Meals_vod__c AS AttendeesWithMeals,
HCPs_With_Meals_vod__c AS HCPsWithMeals,
Estimated_Cost_vod__c AS EstimatedCost,
Committed_Cost_vod__c AS CommittedCost,
Actual_Cost_vod__c AS ActualCost,
NULL AS TotalCostPerAttendee, --MJN_Cost_per_attendee__c
Actual_Meal_Cost_Per_Person_vod__c AS ActualMealCostPerAttendee,
null AS AdditionalItems, --RB_Additional_Items__c
null AS DocumentationRequired,  --RB_Documentation_Required__c
null AS ExplainAttendeeVariance,  --RB_Explain_Attendees_Variance__c
null AS ExplainBudgetVariance,  --RB_Explain_Budget_Variance__c
null AS LegitimateNeed, --RB_Legitimate_need_for_this_activity__c
null AS LocalEvent,  --RB_Only_Local_Event__c
null AS ProcessForHCPSelection,  --RB_Process_HCP_selection_for_the_event__c
null AS ApproverId,  --RB_SLM_Approver__c
cast(null as string) AS EventType,
cast(null as string) AS Status,
cast(null as string) AS RecordType,
Country_vod__c as CountryTempId

FROM LAND_event
) as x

WHERE ROWNUM =1