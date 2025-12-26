CREATE OR REPLACE TEMP VIEW staging_userterritory_hash AS
SELECT
  CONCAT_WS('_', 'Newspage_PH', slsman.CompanyCode, slsman.SalesRepCode) AS UserTerritoryId,
  slsman.SalesRepCode AS UserTerritorySrcId,
  sha1(CONCAT_WS('_', slsman.CompanyCode, slsman.SalesRepCode)) AS hashkey,
  sha1(CONCAT_WS('_', slsman.CompanyCode, slsman.SalesRepCode)) AS semanticHashKey,
  '20010101' As StartDate, 
  null As EndDate,  
  CONCAT_WS('_', 'Newspage_PH', slsman.CompanyCode, slsman.SalesRepCode) as SalesRepId,
  slsman.SalesRepCode as SalesRepSrcId,  
  CONCAT_WS('_', 'Newspage_PH', slsman.CompanyCode, slsman.SalesRepCode) AS SalesTerritoryId,
  slsman.SalesRepCode AS SalesTerritorySrcId,  
  slsman.CompanyCode as Country,
  'Newspage_PH' as source,
  True as IsActive,
  null as LastModifiedById,
  CURRENT_TIMESTAMP() As ETLDate,
  False as IsDeleted,
  slsman.date_id as LastModifiedDate,
  slsman.date_id,
  slsman.Source_Filename  
FROM SALESMAN_dedup slsman
LEFT JOIN MNGR_SLSMAN_CUSTOMER_dedup slsman_cust ON slsman_cust.SalesRepCode = slsman.SalesRepCode AND slsman_cust.CompanyCode = slsman.CompanyCode
GROUP BY slsman.CompanyCode, slsman.SalesRepCode, slsman.Source_Filename, slsman.date_id;

CREATE OR REPLACE TEMP VIEW startEnd 
AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging_userterritory_hash
GROUP BY hashKey;