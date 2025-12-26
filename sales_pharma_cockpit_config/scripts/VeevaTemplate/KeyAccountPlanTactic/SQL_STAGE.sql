CREATE OR REPLACE TEMP VIEW staging_keyaccountplantactic
AS
SELECT 
CONCAT('$source', "_", b.Country, "_", a.KeyAccountPlanTacticSrcId) as KeyAccountPlanTacticId,
a.KeyAccountPlanTacticSrcId,
CONCAT('$source', "_", b.Country, "_", a.SalesRepSrcId) as SalesRepId,
a.SalesRepSrcId,
a.IsDeleted,
a.KeyAccountPlanTacticName,
a.CreatedDate,
a.LastModifiedDate,
a.LastViewedDate,
a.LastReferencedDate,
CONCAT('$source', "_", b.Country, "_", a.KeyAccountPlanSrcId) as KeyAccountPlanId,
a.KeyAccountPlanSrcId,
a.AccountTacticProgress,
a.CompletedAccountTactics,
CONCAT('$source', "_", b.Country, "_", a.ExecProductSrcId) as ExecProductId,
a.ExecProductSrcId,
a.Status,
a.TotalAccountTactics,
a.SourceFile,
current_timestamp as ETLDate,
'$source' as Source,
b.Country,
null as DQ,
null as DQR
FROM dedup_plantactic a
left join $environment.sales_pharma_cockpit_gold.mart_KeyAccountPlan b on a.KeyAccountPlanSrcId = b.KeyAccountPlanSrcId
where b.Source = '$source' and b.Country in $countries