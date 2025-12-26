CREATE OR REPLACE TEMP VIEW dedup_keyactionitem
AS
SELECT 
Id as KeyActionItemSrcId,
OwnerId as SalesRepSrcId,
IsDeleted as IsDeleted,
Name as KeyActionItemName,
RecordTypeId as RecordTypeId,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
Account_Plan_vod__c as KeyAccountPlanSrcId,
Account_Tactic_vod__c as KeyAccountTacticSrcId,
Account_vod__c as ExecAccountSrcId,
Assignee_vod__c as Assignee,
Completed_By_vod__c as CompletedBy,
Completed_Date_vod__c as CompletedDate,
Description_vod__c as Description,
Due_Date_vod__c as DueDate,
Plan_Tactic_vod__c as KeyAccountPlanTacticSrcId,
Share_With_vod__c as ShareWith,
Start_Date_vod__c as StartDate,
Status_vod__c as Status,
Source_Filename as SourceFile
FROM (select d.*,
row_number() over(partition by id order by SystemModstamp desc) rn
from LAND_KeyActionItem d)
where rn = 1;