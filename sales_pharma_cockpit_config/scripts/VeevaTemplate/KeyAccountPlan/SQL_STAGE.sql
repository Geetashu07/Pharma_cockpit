CREATE OR REPLACE TEMP VIEW staging_keyaccountplan
as
SELECT 
concat(a.Source,"_",coalesce(b.Country, c.Country),"_",KeyAccountPlanSrcId) as KeyAccountPlanId,
KeyAccountPlanSrcId,
concat(a.Source,"_",coalesce(b.Country, c.Country),"_",a.SalesRepSrcId) as SalesRepId,
a.SalesRepSrcId,
a.IsDeleted,
a.KeyAccountPlanName,
-- a.StartDate,
-- a.EndDate,
r.Name as RecordType,
a.CreatedDate,
a.LastModifiedDate,
a.LastActivityDate,
a.LastViewedDate,
a.LastReferencedDate,
a.Strengths,
a.Weaknesses,
a.Opportunities,
a.Threats,
concat(a.Source,"_",coalesce(b.Country, c.Country),"_",a.ExecAccountSrcId) as ExecAccountId,
a.ExecAccountSrcId,
a.Type,
a.Description,
a.Status,
a.IsActive,
a.PercentComplete,
a.Source,
coalesce(b.Country, c.Country) as Country,
a.SourceFile,
current_timestamp() AS ETLDate,
cast(null as integer) as DQ,
cast(null as Array<string>) as DQR
FROM dedup_keyaccountplan a
left join staging_recordtype r on a.RecordTypeId = r.Id
left join (select distinct Country,PersonSrcId from $environment.sales_pharma_cockpit_gold.mart_PersonHistory
            where Country in $countries and Source = '$source') b on a.ExecAccountSrcId = b.PersonSrcId
left join (select distinct Country,AccountSrcId from $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2
            where Country in $countries and Source = '$source') c on a.ExecAccountSrcId = c.AccountSrcId
where coalesce(b.Country, c.Country) in $countries






