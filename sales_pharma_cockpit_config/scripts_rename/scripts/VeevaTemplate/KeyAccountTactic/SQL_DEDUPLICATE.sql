CREATE OR REPLACE TEMP VIEW dedup_keyaccounttactic
AS
SELECT 
Id as KeyAccountTacticSrcId,
OwnerId as SalesRepSrcId,
IsDeleted as IsDeleted,
Name as KeyAccountTacticName,
RecordTypeId as RecordTypeId,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
Account_vod__c as ExecAccountSrcId,
Account_Plan_vod__c as KeyAccountPlanSrcId,
Plan_Tactic_vod__c as KeyAccountPlanTacticSrcId,
Complete_vod__c as CompleteFlag,
Description_vod__c as Description,
Product_Strategy_vod__c as ProductStrategy,
Type_vod__c as Type,
Product_Tactic_vod__c as ProductTactic,
Source_Filename as SourceFile
FROM (select d.*,
row_number() over(partition by id order by SystemModstamp desc) rn
from LAND_KeyAccountTactic d)
where rn = 1;