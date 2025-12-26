create or replace temporary view dedup_AccountShare AS

Select 
hashKey,
SemanticHashKey,
concat('$source','_',country,'_', AccountTerritorySrcId) as AccountTerritoryId,
AccountTerritorySrcId,
date_id,
OwnerId, 
IsDeleted,
LastModifiedDate,
LastModifiedById,
SystemModStampKey, --date_format(cast(SystemModStamp as timestamp),'yyyyMMdd')
concat('$source','_',country,'_', ExecAccountSrcId) as ExecAccountId,
ExecAccountSrcId, --Account_vod__c
concat('$source','_',country,'_', SalesTerritorySrcId) as SalesTerritoryId,
SalesTerritorySrcId, --RelatedId
Type,
Country,
RowCause,
UserOrGroupId,
RBTarget,
SourceFile,
CreatedDate,
CreatedById,
date_inserted,
DQ,
DQR
 FROM 
(
SELECT
sha1(CONCAT_WS('_', a.Id, a.AccountId,f.OwnerId,g.RelatedId, a.RowCause, a.UserOrGroupId, st.country,tsf.RBTarget, ARRAY_MAX(ARRAY(a.LastModifiedDate,f.LastModifiedDate)))) AS hashKey,
sha1(CONCAT_WS('_', a.Id, a.AccountId,f.OwnerId,g.RelatedId, a.RowCause, a.UserOrGroupId, st.country,tsf.RBTarget)) AS SemanticHashKey,
row_number() OVER (PARTITION BY (a.Id,a.date_id) ORDER BY a.date_inserted ASC) as ROWNUM,
a.Id as AccountTerritorySrcId, 
a.date_id as date_id,
f.OwnerId as OwnerId, 
g.RelatedId AS SalesTerritorySrcId,
g.Type,
st.country,
IsDeleted as IsDeleted, 
--use max last mod of all tables in join, used to determine start date
ARRAY_MAX(ARRAY(a.LastModifiedDate,f.LastModifiedDate)) AS LastModifiedDate,
a.LastModifiedById,
g.CreatedDate,
g.CreatedById,
NULL as SystemModStampKey, --date_format(cast(SystemModStamp as timestamp),'yyyyMMdd')
a.AccountId as ExecAccountSrcId, --Account_vod__c
RowCause,
a.UserOrGroupId,
tsf.RBTarget as RBTarget,
a.Source_Filename as SourceFile,
a.date_inserted,
NULL as DQ,
NULL as DQR


FROM  $land_table a
--inner join makes it such that if account has no territory assigned 
--it will not make it into the model
--no change to this table over time so dont need to include date join
INNER JOIN dedup_group  g 
    on a.UserOrGroupId = g.Id 

LEFT JOIN 
    (Select  c.AccountId, c.UserOrGroupId as OwnerId, date_id ,LastModifiedDate
    from $land_table c   
    where c.RowCause = 'Owner') f 
    on a.AccountId = f.AccountId 
    AND a.date_id = f.date_id

LEFT JOIN
    (SELECT DISTINCT SalesTerritorySrcId, TerritoryName, Country 
    FROM mart.SalesTerritoryHistory_2
    WHERE source = '$source'
    AND country IN $countries ) st
    ON g.RelatedId=st.SalesTerritorySrcId

LEFT JOIN
    (
        SELECT DISTINCT ExecAccountSrcId, RBTarget,TerritoryName,date_id FROM dedup_AccountTerritoryTSF
    ) tsf
    ON  a.AccountId = tsf.ExecAccountSrcId and
       st.TerritoryName = tsf.TerritoryName and
       a.date_id = tsf.date_id

)
WHERE ROWNUM =1 
AND RowCause NOT IN ('Owner','Rule') 
AND Type LIKE '%Territory%'
AND country in $countries
--lastmod date not updated when record deleted so must be ignored
AND isDeleted=False
