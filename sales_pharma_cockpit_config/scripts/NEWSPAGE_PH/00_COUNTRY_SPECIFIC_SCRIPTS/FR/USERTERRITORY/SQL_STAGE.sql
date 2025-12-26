CREATE OR REPLACE TEMP VIEW staging_userterritory_hash AS
SELECT DISTINCT
  CONCAT_WS('_', 'Newspage_PH', msc.CompanyCode, ah.SalesTerritorySrcId, msc.SalesRepCode) AS UserTerritoryId,
  CONCAT_WS('_', ah.SalesTerritorySrcId, msc.SalesRepCode) AS UserTerritorySrcId,
  sha1(CONCAT_WS('_', msc.CompanyCode, msc.SalesRepCode, ah.SalesTerritorySrcId)) AS hashkey,
  sha1(CONCAT_WS('_', msc.CompanyCode, msc.SalesRepCode, ah.SalesTerritorySrcId)) AS semanticHashKey,
  CONCAT_WS('_', 'Newspage_PH', msc.CompanyCode, msc.SalesRepCode) as SalesRepId,
  msc.SalesRepCode as SalesRepSrcId,  
  ah.SalesTerritoryId,
  ah.SalesTerritorySrcId,  
  msc.CompanyCode as Country,
  'Newspage_PH' as source,
  True as IsActive,
  CURRENT_TIMESTAMP() As ETLDate,
  False as IsDeleted,
  msc.date_id as LastModifiedDate,
  msc.date_id,
  msc.Source_Filename
FROM MNGR_SLSMAN_CUSTOMER_dedup msc
-- INNER JOIN PARTNERPOS_dedup p ON msc.CompanyCode = p.CompanyCode AND msc.POSCode = p.POSCode
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2 ah ON CONCAT_WS('_', 'Newspage_PH', msc.CompanyCode, msc.POSCode) = ah.ExecAccountId AND msc.date_id BETWEEN ah.StartDate AND ah.EndDate
WHERE ah.SalesTerritoryId IS NOT NULL AND msc.SalesRepCode IS NOT NULL;

CREATE OR REPLACE TEMP VIEW startEnd 
AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging_userterritory_hash
GROUP BY hashKey;