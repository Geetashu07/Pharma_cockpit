CREATE OR REPLACE TEMP VIEW staging_keyaccountteammember
AS
SELECT
CONCAT('$source',"_",b.Country,"_",a.KeyAccountTeamMemberSrcId) as KeyAccountTeamMemberId,
a.KeyAccountTeamMemberSrcId,
CONCAT('$source',"_",b.Country,"_",a.SalesRepSrcId) as SalesRepId,
a.SalesRepSrcId,
a.IsDeleted,
a.KeyAccountTeamMemberBusinessId,
a.CreatedDate,
a.LastModifiedDate,
CONCAT('$source',"_",b.Country,"_",a.KeyAccountPlanSrcId) as KeyAccountPlanId,
a.KeyAccountPlanSrcId,
a.Role,
a.TeamMemberName,
a.TeamMember,
r.name as RecordType,
a.SourceFile,
current_timestamp as ETLDate,
'$source' as Source,
b.Country as Country,
null as DQ,
null as DQR
FROM dedup_keyaccountteammember a
left join staging_recordtype r on a.RecordTypeId = r.Id
left join $environment.sales_pharma_cockpit_gold.mart_KeyAccountPlan b on a.KeyAccountPlanSrcId = b.KeyAccountPlanSrcId
where b.Country in $countries and b.Source = '$source'