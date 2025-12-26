CREATE OR REPLACE TEMP VIEW staging_salesrep 
AS
SELECT sha1(CONCAT_WS('_', CompanyCode, SalesRepCode, SalesRepName, SalesManStatus, SalesRepType, ManagerCode, ManagerName, date_id)) AS hashkey
       , sha1(CONCAT_WS('_', CompanyCode, SalesRepCode, SalesRepName, SalesManStatus, SalesRepType, ManagerCode, ManagerName)) AS semanticHashKey
       , CompanyCode AS Country
       , 'Newspage_PH' AS Source
       , concat('Newspage_PH_',CompanyCode,'_',SalesRepCode) AS SalesRepId
       , SalesRepCode AS SalesRepSrcId
       , SalesRepName AS Username
       , element_at(split(SalesRepName,'[ ]'),-1) AS LastName
       , element_at(split(SalesRepName,'[ ]'),1) AS FirstName
       , SalesRepName AS DisplayName
       , 20000101 AS StartDate
       , null AS EndDate
       , SalesManStatus AS SalesRepStatus_LOV
       , null AS SalesRepStatus
       , SalesRepType AS SalesTeamName_LOV
       , null AS SalesTeamName
       , null AS Email
       , SalesRepType AS SalesRepProfile_LOV
       , null AS SalesRepProfile
       , PartnerCode AS Channel_LOV
       , null AS Channel
       , null AS ExternalId
       , null AS ManualTeamOverride
       , concat('Newspage_PH_',CompanyCode,'_',ManagerCode) AS ManagerId
       , ManagerCode as ManagerSrcId
       , null AS CreatedDate
       , date_id AS LastModifiedDate
       , null AS LastModifiedById
       , null AS SystemModstamp
       , CURRENT_TIMESTAMP() AS ETLDate
       , date_id
       , Source_Filename
FROM SALESMAN_dedup;


CREATE OR REPLACE TEMP VIEW startEnd 
AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging_salesrep
GROUP BY hashKey;