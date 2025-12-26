CREATE OR REPLACE TEMP VIEW dedup_keyaccountplan
AS
SELECT 
Id as KeyAccountPlanSrcId,
OwnerId as SalesRepSrcId,
IsDeleted,
Name as KeyAccountPlanName,
RB_Start_Date__c as StartDate,
RB_End_Date__c as EndDate,
RecordTypeId,
CreatedDate,
LastModifiedDate,
LastActivityDate,
LastViewedDate,
LastReferencedDate,
Strengths__c as Strengths,
Weaknesses__c as Weaknesses,
Opportunities__c as Opportunities,
Threats__c as Threats,
Account_vod__c as ExecAccountSrcId,
Type__c as Type,
Description_vod__c as Description,
Status__c as Status,
Active_vod__c as IsActive,
Percent_Complete_vod__c as PercentComplete,
'$source' as Source,
Source_Filename as SourceFile
FROM (select d.*,
row_number() over(partition by id order by SystemModstamp desc) rn
from LAND_KeyAccountPlan d)
where rn = 1;