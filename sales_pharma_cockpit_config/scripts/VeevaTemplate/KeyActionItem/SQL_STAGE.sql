CREATE OR REPLACE TEMP VIEW staging_keyactionitem
AS
SELECT
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.KeyActionItemSrcId) as KeyActionItemId,
a.KeyActionItemSrcId,
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.SalesRepSrcId) as SalesRepId,
a.SalesRepSrcId,
a.IsDeleted,
a.KeyActionItemName,
a.CreatedDate,
a.LastModifiedDate,
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.KeyAccountPlanSrcId) as KeyAccountPlanId,
a.KeyAccountPlanSrcId,
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.KeyAccountTacticSrcId) as KeyAccountTacticId,
a.KeyAccountTacticSrcId,
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.ExecAccountSrcId) as ExecAccountId,
a.ExecAccountSrcId,
a.Assignee,
a.CompletedBy,
a.CompletedDate,
a.Description,
a.DueDate,
CONCAT('$source',"_",coalesce(c.Country, b.Country),"_",a.KeyAccountPlanTacticSrcId) as KeyAccountPlanTacticId,
a.KeyAccountPlanTacticSrcId,
a.ShareWith,
a.StartDate,
a.Status,
r.name as RecordType,
a.SourceFile,
current_timestamp as ETLDate,
'$source' as Source,
coalesce(c.Country, b.Country) as Country,
null as DQ,
null as DQR
FROM dedup_keyactionitem a
left join staging_recordtype r on a.RecordTypeId = r.Id
left join $environment.sales_pharma_cockpit_gold.mart_KeyAccountPlanTactic b on a.KeyAccountPlanTacticSrcId = b.KeyAccountPlanTacticSrcId
left join $environment.sales_pharma_cockpit_gold.mart_KeyAccountPlan c on a.KeyAccountPlanSrcId = c.KeyAccountPlanSrcId
where coalesce(c.Country, b.Country) in $countries and coalesce(c.Source, b.Source) = '$source'