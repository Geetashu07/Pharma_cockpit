CREATE OR REPLACE TEMPORARY VIEW STAGING_DIM_ACCOUNT_TERR_2 AS
SELECT DISTINCT
  CONCAT_WS('_', 'Newspage_PH', slsman_cust.CompanyCode, slsman_cust.POSCode, slsman_cust.SalesRepCode) AS AccountTerritoryId,
  sha1(CONCAT_WS('_', slsman_cust.CompanyCode, slsman_cust.POSCode, slsman_cust.SalesRepCode)) AS account_territory_hashKey,
  CONCAT_WS('_', slsman_cust.POSCode, slsman_cust.SalesRepCode) as AccountTerritorySrcId,  
  CONCAT_WS('_', 'Newspage_PH', slsman_cust.CompanyCode, slsman_cust.POSCode) as ExecAccountId,
  slsman_cust.POSCode as ExecAccountSrcId,
  CONCAT_WS('_', 'Newspage_PH', slsman_cust.CompanyCode, slsman_cust.SalesRepCode) AS SalesTerritoryId,
  slsman_cust.SalesRepCode AS SalesTerritorySrcId,
  null as RBTarget,
  slsman_cust.CompanyCode as Country,
  'Newspage_PH' as source,  
  null as CreatedById,
  null as CreatedDate,
  slsman_cust.date_id as LastModifiedDate,
  slsman_cust.date_id,
  null as OwnerId,
  null as OwnerSrcId,
  null as RowCause,  
  current_timestamp() as ETLDate,
  false as IsDeleted,
  null as LastModifiedById,
  slsman_cust.Source_Filename as SourceFile,
  null as DQ,
  null as DQR
FROM MNGR_SLSMAN_CUSTOMER_dedup slsman_cust
INNER JOIN SALESMAN_dedup slsman ON slsman_cust.SalesRepCode = slsman.SalesRepCode AND slsman_cust.CompanyCode = slsman.CompanyCode;

CREATE OR REPLACE TEMP VIEW startEnd_account_territory AS
--Use min last modified date to determine start of record, last time it was visible to determine end
SELECT account_territory_hashKey AS HashKey, MIN(DATE_ID) AS StartDate, MAX(DATE_ID)  AS EndDate
FROM STAGING_DIM_ACCOUNT_TERR_2
GROUP BY account_territory_hashKey;

CREATE OR REPLACE TEMP VIEW merge_final_account_territory AS 
select
	AccountTerritoryId,
	AccountTerritorySrcId,
	SalesTerritoryId,
	SalesTerritorySrcId,
	ExecAccountId,
	ExecAccountSrcId,
	Country,
	Source,
	StartDate,
	EndDate, 
	CreatedById,
	CreatedDate,
	date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd') AS LastModifiedDate, 
	DATE_ID,
	ETLDate,
	OwnerId,
	IsDeleted,
	SourceFile,
	DQ,
	DQR
FROM startEnd_account_territory t1
LEFT JOIN STAGING_DIM_ACCOUNT_TERR_2 t2
    ON t1.HashKey = t2.account_territory_hashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries;