CREATE OR REPLACE TEMPORARY VIEW STAGING_DIM_ACCOUNT_TERR_2 AS
SELECT 
	sha1(CONCAT_WS('_', POSCode, CompanyCode,NodeId)) AS account_territory_hashKey, 
	concat(Source, '_',CompanyCode,'_',NodeId,'_',POSCode) AS AccountTerritoryId,
	concat(NodeId,'_',POSCode) AS AccountTerritorySrcId,
	concat(Source, '_',CompanyCode,'_',NodeId) AS SalesTerritoryId,
	NodeId AS SalesTerritorySrcId,

	concat(Source, '_', CompanyCode, '_', POSCode) AS ExecAccountId,
	POSCode AS ExecAccountSrcId,
	CompanyCode AS Country,
	Source,
	null As CreatedById,
	null AS CreatedDate,
	DATE_ID as LastModifiedDate,
	DATE_ID,
	current_timestamp() as ETLDate,
	null AS OwnerId,
	0 AS IsDeleted,
	SourceFile AS SourceFile,
	null AS DQ,
	null AS DQR


FROM
	DEDUP_DIM_ACCOUNT_TERRITORY_2;
	
	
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