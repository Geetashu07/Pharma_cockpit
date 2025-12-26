create or replace temporary view staging_eventexpense as    
select   
EventExpenseSrcId,
IsDeleted,
cast(EventCanceled as BOOLEAN) as EventCanceled,
EventSrcId,
EventIncurredAccountSrcId,
EventIncurredAttendeeSrcId,
IncurredExpenseSpeaker,
EventIncurredTeamMemberSrcId,
IncurredExpenseVendor,
IncurredExpenseVenue,
IncurredExpense,
PayeeAccount,
PayeeAttendee,
PayeeSpeaker, 
PayeeTeamMember,
PayeeVendor,
PayeeVenue,
Payee,
PaymentDate,
PaymentDueDate,
Status,
cast(Actual as Double) as Actual,
cast(Committed as Double) as Committed,
SplitLines,
CreatedDate,
LastModifiedDate,
cast("Veeva_IFCN_NA" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile

FROM dedup_eventexpense


