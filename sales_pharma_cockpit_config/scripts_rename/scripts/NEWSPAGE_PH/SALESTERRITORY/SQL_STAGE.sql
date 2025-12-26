CREATE OR REPLACE TEMP VIEW stage_salesterritory AS
SELECT
  CONCAT_WS('_', 'Newspage_PH', slsman.CompanyCode, slsman.SalesRepCode) AS SalesTerritoryId,
  slsman.SalesRepCode AS SalesTerritorySrcId,  
  '20000101' AS StartDate,
  NULL As EndDate,  
  slsman.CompanyCode as Country,
  'Newspage_PH' as source,
  null as Description,
  null as ExternalId,
  sha1(CONCAT_WS('_', slsman.CompanyCode, slsman.SalesRepCode, slsman.SalesRepName, slsman.ManagerCode, slsman.ManagerName, slsman.date_id)) as hashKey,
  sha1(CONCAT_WS('_', slsman.CompanyCode, slsman.SalesRepCode, slsman.SalesRepName, slsman.ManagerCode, slsman.ManagerName)) as SemanticHashKey,
  if(slsman.ManagerCode is NULL, 1, 0) AS IsParent,
  null as LastModifiedById,  
  slsman.ManagerCode as ParentTerritorySrcId,
  CONCAT('Newspage_PH', '_', slsman.CompanyCode, '_', slsman.ManagerCode) as ParentTerritoryID,
  null as TerritoryCycleTeam,  null as SystemModstamp,  
  slsman.SalesRepName as TerritoryName, 
  'REP' as TerritoryCategory,
  CURRENT_TIMESTAMP() AS ETLDate,
  slsman.date_id as LastModifiedDate,
  slsman.Source_Filename,
  slsman.date_id
FROM SALESMAN_dedup slsman
LEFT JOIN MNGR_SLSMAN_CUSTOMER_dedup slsman_cust ON slsman_cust.SalesRepCode = slsman.SalesRepCode AND slsman_cust.CompanyCode = slsman.CompanyCode
GROUP BY slsman.CompanyCode, slsman.SalesRepCode, slsman.SalesRepName, slsman.ManagerCode, slsman.ManagerName, slsman.Source_Filename, slsman.date_id;


CREATE OR REPLACE TEMP VIEW startEnd AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id) AS EndDate
FROM stage_salesterritory
GROUP BY hashKey;