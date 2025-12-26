create or replace temporary view staging_salesrep as 
select * from (
select   
concat("Veeva_",d.Country,"_",d.SalesRepSrcId) AS SalesRepId,
DATE_ID,
d.SystemModStamp,
d.SystemModStampKey,
d.SalesRepSrcId,
d.SalesTeamId,
d.SalesTeamName,
d.SalesTeamName_LOV,
cast(NULL as STRING) as ManualTeamOverride,
d.Country as Country,
cast("Veeva" as STRING) AS Source,
d.SourceFile,
d.CreatedDate,
d.LastModifiedDate,
current_timestamp() AS ETLDate,
d.UserName,
d.FirstName,
d.LastName,
d.DisplayName,
d.HireDate,
d.LeaveDate,
d.UserRoleSrcId,
d.SalesRepStatus_LOV,
d.ExternalId,
d.Area,
d.ManagerId,
d.Region,
d.SubRegion,
d.SubRegionManager,
d.District,
d.Territory,
d.LastSynchDate,
d.EMail,
d.LineOfBusiness,
cast(d.NoDaysSinceLastSynch as DOUBLE) as NoDaysSinceLastSynch,
d.ProfileSrcId,
cast(0 as BOOLEAN) as IsDeleted,

d.SalesRepStatus,
CASE WHEN d.LineOfBusiness = 'HCP' then 'Medical' else d.LineOfBusiness END as Channel_LOV,
null as Channel,
null as DQ,
null as DQR,
row_number() over(partition by d.SalesRepSrcId, d.SystemModStampKey order by d.SystemModStamp desc) as rnd

FROM dedup_salesrep as d where d.Country in $countries) as y
where  rnd=1

;

create or replace temporary view staging_managers as 
select * from
(select  
SalesRepSrcId,
DisplayName,
ManagerId,
SystemModStampKey,
row_number() over(partition by SalesRepSrcId, SystemModStampKey order by SystemModStampKey desc) as rn_2
FROM
(SELECT
SalesRepSrcId,
DisplayName,
ManagerId,
SystemModStampKey
FROM staging_salesrep
UNION ALL
SELECT
SalesRepSrcId,
DisplayName,
ManagerId,
coalesce(StartDate,20100101) as SystemModStampKey

FROM $environment.sales_pharma_cockpit_gold.mart_sales_rep_history
where Country in $countries and Source = 'Veeva' ) as y) as z
where rn_2 =1
