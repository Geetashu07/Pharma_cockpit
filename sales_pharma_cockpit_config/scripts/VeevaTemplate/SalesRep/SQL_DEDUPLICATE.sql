create or replace temporary view dedup_salesrep AS
SELECT * FROM (
Select
row_number() over (partition by Id, DATE_ID order by SystemModStamp DESC ) as row_num,
Id AS SalesRepSrcId,
DATE_ID,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey,
cast(NULL as STRING) AS SalesTeamId,
Division AS SalesTeamName,
coalesce(RB_Division_c, Division) AS SalesTeamName_LOV,
CASE WHEN RB_Line_of_Business__c != 'HCP' AND Country='Spain' THEN 'ES' ELSE Country END AS Country,
--test
--sdf
--dfsf
Source_Filename as SourceFile,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
Username AS UserName,
FirstName AS FirstName,
LastName AS LastName,
Name AS DisplayName,
cast(NULL as TIMESTAMP) AS HireDate,
cast(NULL as TIMESTAMP) AS LeaveDate,
UserRoleId AS UserRoleSrcId,
IsActive AS SalesRepStatus_LOV,
SMB_Alias_External_Id__c AS ExternalId,
cast(NULL as STRING) AS Area,
ManagerId AS ManagerId,
cast(NULL as STRING) AS Region,
cast(NULL as STRING) AS SubRegion,
cast(NULL as STRING) AS SubRegionManager,
cast(NULL as STRING) AS District,
cast(NULL as STRING) AS Territory,
Last_iPad_Sync_vod__c AS LastSynchDate,
Email AS EMail,
Nr_of_days_since_last_sync_KPI__c AS NoDaysSinceLastSynch,
ProfileId AS ProfileSrcId,
cast(concat('Veeva_',Country,'_Empty_',Id) as STRING) as SalesTerritorySrcId,
cast(NULL as STRING) as SalesRepStatus,
RB_Line_of_Business__c as LineOfBusiness,
SystemModstamp
-- case when SystemModstamp > cast('2019-11-25' as timestamp) then SystemModstamp else CreatedDate end  AS SystemModstamp
FROM LAND_salesrep ) as x
where row_num = 1