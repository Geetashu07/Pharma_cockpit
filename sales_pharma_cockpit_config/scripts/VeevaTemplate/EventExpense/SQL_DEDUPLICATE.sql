create or replace temporary view dedup_eventexpense AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id AS EventExpenseSrcId,
IsDeleted,
Event_Canceled_vod__c as EventCanceled,
Event_vod__c as EventSrcId,
Incurred_Expense_Account_vod__c as EventIncurredAccountSrcId,
Incurred_Expense_Attendee_vod__c as EventIncurredAttendeeSrcId,
Incurred_Expense_Speaker_vod__c as IncurredExpenseSpeaker,
Incurred_Expense_Team_Member_vod__c as EventIncurredTeamMemberSrcId,
Incurred_Expense_Vendor_vod__c as IncurredExpenseVendor,
Incurred_Expense_Venue_vod__c as IncurredExpenseVenue,
Incurred_Expense_vod__c as IncurredExpense,
Payee_Account_vod__c as PayeeAccount,
Payee_Attendee_vod__c as PayeeAttendee,
Payee_Speaker_vod__c as PayeeSpeaker, 
Payee_Team_Member_vod__c as PayeeTeamMember,
Payee_Vendor_vod__c as PayeeVendor,
Payee_Venue_vod__c as PayeeVenue,
Payee_vod__c as Payee,
Payment_Date_vod__c as PaymentDate,
Payment_Due_Date_vod__c as PaymentDueDate,
Status_vod__c as Status,
Actual_vod__c as Actual,
Committed_vod__c as Committed,
Split_Lines_vod__c as SplitLines,
CreatedDate,
LastModifiedDate,
Source_Filename as SourceFile

FROM LAND_eventexpense ) as x
WHERE ROWNUM = 1