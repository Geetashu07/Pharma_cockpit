CREATE OR REPLACE TEMP VIEW staging_userterritory
AS
select Country
       , Source
	   , UserTerritoryId
	   , first(UserTerritorySrcId) As UserTerritorySrcId
	   , SalesRepId
	   , first(SalesRepSrcId) As SalesRepSrcId
	   , SalesTerritoryId
	   , first(SalesTerritorySrcId) As SalesTerritorySrcId
	   , first(IsActive) As IsActive
	   , first(StartDate) As StartDate
	   , first(EndDate) As EndDate
	   , first(LastModifiedDate) As LastModifiedDate
	   , first(LastModifiedById) As LastModifiedById
	   , first(SystemModstamp) AS SystemModstamp
	   , first(ETLDate) As ETLDate
	   , date_id as date_id
  from
  (select tree.CompanyCode As Country
          , 'Newspage_HC' As Source
		  , concat('Newspage_HC_',rep.CompanyCode,'_',tree.NodeId,'_',rep.SalesRepCode) As UserTerritoryId
		  , concat(tree.NodeId,'_',rep.SalesRepCode) As UserTerritorySrcId
		  , concat('Newspage_HC_',rep.CompanyCode,'_',rep.SalesRepCode) As SalesRepId
		  , rep.SalesRepCode As SalesRepSrcId
		  , concat('Newspage_HC_',tree.CompanyCode,'_',tree.NodeId) As SalesTerritoryId
		  , tree.NodeId As SalesTerritorySrcId
		  , 1 As IsActive, '20010101' As StartDate
		  , null As EndDate
		  , date_id As LastModifiedDate
		  , null As LastModifiedById
		  , null As SystemModstamp
		  , CURRENT_TIMESTAMP() As ETLDate
		  , date_id
    from dedup_salesterritory_dim tree
         join (select CompanyCode
		              , PartnerCode
					  , POSCode
					  , first(POSDesc) As POSDesc
					  , first(SalesRepCode) As SalesRepCode 
			     from dedup_userterritory_dim
                 group by CompanyCode, PartnerCode, POSCode) store 
		 on tree.POSCode = store.POSCode
         join (select CompanyCode, SalesRepCode 
		         from EMPLOYEE_dedup 
                group by CompanyCode, SalesRepCode) rep 
		 on store.SalesRepCode = rep.SalesRepCode) RepToTerr
where RepToTerr.Country = 'MX'
group by Country, Source, UserTerritoryId, SalesRepId, SalesTerritoryId,date_id;



CREATE OR REPLACE TEMP VIEW staging_userterritory_hash
AS
SELECT sha1(CONCAT_WS('_', Country, Source, UserTerritoryId, UserTerritorySrcId, SalesRepId, SalesRepSrcId, SalesTerritoryId, SalesTerritorySrcId, IsActive)) AS hashkey 
       --, sha1(CONCAT_WS('_', Country, Source, UserTerritoryId, UserTerritorySrcId, SalesRepId, SalesRepSrcId, SalesTerritoryId, SalesTerritorySrcId, IsActive)) AS semanticHashKey
	   , *
FROM staging_userterritory;

CREATE OR REPLACE TEMP VIEW startEnd 
AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging_userterritory_hash
GROUP BY hashKey


