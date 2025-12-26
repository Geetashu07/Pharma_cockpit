create or replace temporary view staging_profile as    
select   

ProfileSrcId,
Name

FROM dedup_profile
;

create or replace temporary view staging as

select  
a_a33.SalesRepId,
a_a33.SalesRepSrcId,
a_a33.DATE_ID,
a_a33.SystemModStampKeyOriginal as SystemModStampKey,
a_a33.SalesTeamId,
a_a33.SalesTeamName,
a_a33.SalesTeamName_LOV,
a_a33.ManualTeamOverride,
a_a33.Country,
a_a33.Source,
a_a33.SourceFile,
a_a33.CreatedDate,
a_a33.LastModifiedDate,
a_a33.ETLDate,
a_a33.UserName,
a_a33.FirstName,
a_a33.LastName,
a_a33.DisplayName,
a_a33.HireDate,
a_a33.LeaveDate,
a_a33.UserRoleSrcId,
a_a33.SalesRepStatus_LOV,
a_a33.ExternalId,
a_a33.ManagerId,
a_a33.SubRegionManager,
a_a33.LastSynchDate,
a_a33.EMail,
a_a33.NoDaysSinceLastSynch,
a_a33.ProfileSrcId,
a_a33.LineOfBusiness,
a_a33.AreaManager,
a_a33.RegionManager,
a_a33.DistrictManager,
a_a33.IsDeleted,
a_a33.SalesRepRole,
a_a33.SalesRepProfile,
a_a33.SalesRepProfile_LOV,
a_a33.SalesRepStatus,
a_a33.Channel_LOV,
a_a33.Channel,
a_a33.DQ,
a_a33.DQR

FROM
(
select /*+ broadcast(a33) */

a_a22.SalesRepId,
a_a22.SalesRepSrcId,
a_a22.DATE_ID,
a_a22.SystemModStampKeyOriginal,
a33.SystemModStampKey,
a_a22.SalesTeamId,
a_a22.SalesTeamName,
a_a22.SalesTeamName_LOV,
a_a22.ManualTeamOverride,
a_a22.Country,
a_a22.Source,
a_a22.SourceFile,
a_a22.CreatedDate,
a_a22.LastModifiedDate,
a_a22.ETLDate,
a_a22.UserName,
a_a22.FirstName,
a_a22.LastName,
a_a22.DisplayName,
a_a22.HireDate,
a_a22.LeaveDate,
a_a22.UserRoleSrcId,
a_a22.SalesRepStatus_LOV,
a_a22.ExternalId,
a_a22.ManagerId,
a_a22.SubRegionManager,
a_a22.LastSynchDate,
a_a22.EMail,
a_a22.NoDaysSinceLastSynch,
a_a22.ProfileSrcId,
a_a22.LineOfBusiness,
a_a22.AreaManager,
a_a22.AreaManagerId,
a_a22.IsDeleted,
a_a22.SalesRepRole,
a_a22.SalesRepProfile,
a_a22.SalesRepProfile_LOV,
a_a22.SalesRepStatus,
a_a22.Channel_LOV,
a_a22.Channel,
a_a22.DQ,
a_a22.DQR,
a_a22.RegionManager,
a_a22.RegionManagerId,
a33.DisplayName as DistrictManager

FROM
(
select /*+ broadcast(a22) */ 
a_a11.SalesRepId,
a_a11.SalesRepSrcId,
a_a11.DATE_ID,
a_a11.SystemModStampKeyOriginal,
a22.SystemModStampKey,
a_a11.SalesTeamId,
a_a11.SalesTeamName,
a_a11.SalesTeamName_LOV,
a_a11.ManualTeamOverride,
a_a11.Country,
a_a11.Source,
a_a11.SourceFile,
a_a11.CreatedDate,
a_a11.LastModifiedDate,
a_a11.ETLDate,
a_a11.UserName,
a_a11.FirstName,
a_a11.LastName,
a_a11.DisplayName,
a_a11.HireDate,
a_a11.LeaveDate,
a_a11.UserRoleSrcId,
a_a11.SalesRepStatus_LOV,
a_a11.ExternalId,
a_a11.ManagerId,
a_a11.SubRegionManager,
a_a11.LastSynchDate,
a_a11.EMail,
a_a11.NoDaysSinceLastSynch,
a_a11.ProfileSrcId,
a_a11.LineOfBusiness,
a_a11.AreaManager,
a_a11.AreaManagerId,
a_a11.IsDeleted,
a_a11.SalesRepRole,
a_a11.SalesRepProfile,
a_a11.SalesRepProfile_LOV,
a_a11.SalesRepStatus,
a_a11.Channel_LOV,
a_a11.Channel,
a_a11.DQ,
a_a11.DQR,
a22.DisplayName as RegionManager,
a22.ManagerId as RegionManagerId

 FROM 
(
select /*+ broadcast(a11) */ 

a.SalesRepId,
a.SalesRepSrcId,
a.DATE_ID,
a.SystemModStampKey as SystemModStampKeyOriginal,
a11.SystemModStampKey,
a.SalesTeamId,
a.SalesTeamName,
a.SalesTeamName_LOV,
a.ManualTeamOverride,
a.Country,
a.Source,
a.SourceFile,
a.CreatedDate,
a.LastModifiedDate,
a.ETLDate,
a.UserName,
a.FirstName,
a.LastName,
a.DisplayName,
a.HireDate,
a.LeaveDate,
a.UserRoleSrcId,
a.SalesRepStatus_LOV,
a.ExternalId,
a.ManagerId,
a.SubRegionManager,
a.LastSynchDate,
a.EMail,
a.NoDaysSinceLastSynch,
a.ProfileSrcId,
a.LineOfBusiness,
a11.DisplayName AS AreaManager,
a11.ManagerId  AS AreaManagerId,

a.IsDeleted,
coalesce(u.Name,"-1") as SalesRepRole,
coalesce(p.Name,"-1") as SalesRepProfile,
coalesce(p.Name,"-1") as SalesRepProfile_LOV,
a.SalesRepStatus,
a.Channel_LOV,
a.Channel,
null as DQ,
null as DQR


 FROM
staging_salesrep as a 
LEFT JOIN (SELECT *, COALESCE(LEAD(SystemModStampKey) OVER(PARTITION BY SalesRepSrcId  ORDER BY  SystemModStampKey ASC ),99999999) as LeadSystemModStampKey FROM staging_managers)  as a11 ON a.ManagerId = a11.SalesRepSrcId    
   AND a.SystemModStampKey >=a11.SystemModStampKey  AND a.SystemModStampKey<a11.LeadSystemModStampKey

LEFT JOIN staging_userrole as u on a.UserRoleSrcId = u.UserRoleSrcId 
LEFT JOIN staging_profile as p on a.ProfileSrcId = p.ProfileSrcId )  as a_a11   
LEFT JOIN (SELECT *, COALESCE(LEAD(SystemModStampKey) OVER(PARTITION BY SalesRepSrcId  ORDER BY  SystemModStampKey ASC ),99999999) as LeadSystemModStampKey FROM staging_managers) as a22 on a_a11.AreaManagerId = a22.SalesRepSrcId   
AND a_a11.SystemModStampKey >=a22.SystemModStampKey  AND a_a11.SystemModStampKey<a22.LeadSystemModStampKey
) a_a22
LEFT JOIN (SELECT *, COALESCE(LEAD(SystemModStampKey) OVER(PARTITION BY SalesRepSrcId  ORDER BY  SystemModStampKey ASC ),99999999) as LeadSystemModStampKey FROM staging_managers)  as a33 on a_a22.RegionManagerId = a33.SalesRepSrcId 
AND a_a22.SystemModStampKey >=a33.SystemModStampKey  AND a_a22.SystemModStampKey<a33.LeadSystemModStampKey
) a_a33

