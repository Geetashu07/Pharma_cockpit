CREATE OR REPLACE TEMP VIEW dedup_keyaccountteammember
AS
SELECT 
Id as KeyAccountTeamMemberSrcId,
OwnerId as SalesRepSrcId,
IsDeleted as IsDeleted,
Name as KeyAccountTeamMemberBusinessId,
RecordTypeId as RecordTypeId,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
Account_Plan_vod__c as KeyAccountPlanSrcId,
Role_vod__c as Role,
Team_Member_Name_vod__c as TeamMemberName,
Team_Member_vod__c as TeamMember,
Source_Filename as SourceFile
FROM (select d.*,
row_number() over(partition by id order by SystemModstamp desc) rn
from LAND_KeyAccountTeamMember d)
where rn = 1;