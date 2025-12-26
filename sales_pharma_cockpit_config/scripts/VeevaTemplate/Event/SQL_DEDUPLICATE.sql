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
Event_Type__c AS EventType_LOV,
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
Total_Cost_Per_Attendee__c AS TotalCostPerAttendee,
Actual_Meal_Cost_Per_Person_vod__c AS ActualMealCostPerAttendee,
RB_Additional_Items__c AS AdditionalItems,
RB_Documentation_Required__c AS DocumentationRequired,
RB_Explain_Attendees_Variance__c AS ExplainAttendeeVariance,
RB_Explain_Budget_Variance__c AS ExplainBudgetVariance,
RB_Legitimate_need_for_this_activity__c AS LegitimateNeed,
RB_Only_Local_Event__c AS LocalEvent,
RB_Process_HCP_selection_for_the_event__c AS ProcessForHCPSelection,
RB_SLM_Approver__c AS ApproverId,
cast(null as string) AS EventType,
cast(null as string) AS Status,
cast(null as string) AS RecordType,
Country_vod__c as CountryTempId,
CreatedById as CreatorId,
-- RB_P0065_Audience_Geography__c as AttendeeGeography, 
-- RB_P0065_CME_Purpose__c as Purpose,
--^needs to be vod_c for veeva_na85
-- RB_Meeting_Platform__c as EventPlatform,
CurrencyIsoCode as CurrencyIsoCode
FROM LAND_event
) as x

WHERE ROWNUM =1