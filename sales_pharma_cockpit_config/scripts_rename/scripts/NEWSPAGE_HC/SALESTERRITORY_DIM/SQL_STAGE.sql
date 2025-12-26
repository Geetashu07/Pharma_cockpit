CREATE OR REPLACE TEMP VIEW stage_salesterritory AS
SELECT sha1(CONCAT_WS('_',CompanyCode,NodeId,NodeDesc,PnodeId,date_id)) AS hashKey
       , sha1(CONCAT_WS('_',CompanyCode,NodeId,NodeDesc,PnodeId)) AS semanticHashKey
       , CompanyCode AS Country
       , 'Newspage_HC' AS Source
       , concat('Newspage_HC_',CompanyCode,'_',NodeId) AS SalesTerritoryId
       , concat('Newspage_HC_',CompanyCode,'_',PNodeId) AS ParentTerritoryId
	   , NodeId AS SalesTerritorySrcId
	   , NodeDesc AS TerritoryName
	   , '20000101' AS StartDate
	   , NULL As EndDate
       , NULL AS TerritoryCategory
	   , NodeDesc AS Description
	   , if(PNodeId is null,0,1) AS IsParent
	   , PnodeId AS ParentTerritorySrcId
	   , NULL AS ExternalId
	   , date_id AS LastModifiedDate
	   , NULL AS LastModifiedById
	   , NULL AS SystemModstamp
	   , CURRENT_TIMESTAMP() AS ETLDate
       , date_id
       , Source_Filename
FROM dedup_salesterritory_dim;


CREATE OR REPLACE TEMP VIEW startEnd AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id) AS EndDate
FROM stage_salesterritory
GROUP BY hashKey;