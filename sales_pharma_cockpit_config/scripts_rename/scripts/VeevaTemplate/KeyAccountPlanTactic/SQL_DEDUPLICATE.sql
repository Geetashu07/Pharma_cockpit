CREATE OR REPLACE TEMP VIEW dedup_plantactic
AS
SELECT 
Id as KeyAccountPlanTacticSrcId,
OwnerId as SalesRepSrcId,
IsDeleted as IsDeleted,
Name as KeyAccountPlanTacticName,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
LastViewedDate as LastViewedDate,
LastReferencedDate as LastReferencedDate,
Account_Plan_vod__c as KeyAccountPlanSrcId,
Account_Tactic_Progress_vod__c as AccountTacticProgress,
Completed_Account_Tactics_vod__c as CompletedAccountTactics,
Product_vod__c as ExecProductSrcId,
Status_vod__c as Status,
Total_Account_Tactics_vod__c as TotalAccountTactics,
Source_Filename as SourceFile
FROM (select d.*,
row_number() over(partition by id order by SystemModstamp desc) rn
from LAND_KeyAccountPlanTactic d)
where rn = 1;