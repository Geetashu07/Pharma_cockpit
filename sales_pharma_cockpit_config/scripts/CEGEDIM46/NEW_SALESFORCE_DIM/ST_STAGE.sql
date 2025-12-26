--get historice territory to country assignments to assist identifying countries for vacant territories

CREATE OR REPLACE TEMP VIEW st_country AS
SELECT *
FROM
(SELECT SalesTerritorySrcId, country, row_number() over (partition by SalesTerritorySrcId order by startdate asc) AS row_n 
FROM $environment.sales_pharma_cockpit_gold.mart_salesterritoryhistory_2 
WHERE source = '$source'
AND country in $countries)
WHERE row_n=1

;
CREATE OR REPLACE TEMP VIEW staging  AS
SELECT hashKey
       , semanticHashKey
       , SalesTerritoryId
       , SalesTerritorySrcId
       , Country
       , TerritoryName
       , ParentTerritoryId
       , ParentTerritorySrcId
       , ExternalId
       , TerritoryCategory
       , Source
       , employee_country
       , historic_country
       , date_id
       , SourceFile
       , ETLDate
       , DQ
       , DQR

 FROM(
       SELECT *
              , ROW_NUMBER() OVER (PARTITION BY hashKey, SourceFile ORDER BY hashKey) rn
		 FROM (
                 SELECT sha1(CONCAT_WS('_', t1.ALIGNMENT_ID, COALESCE(t2.country, t3.country, t4.country_code), 
                                             t1.ALIGNMENT_NAME,t1.MANAGER_ALIGNMENT_ID,  
                                             t1.EXTERNAL_ID_1 , t1.date_id)) AS hashKey,
                          sha1(CONCAT_WS('_', t1.ALIGNMENT_ID, COALESCE(t2.country, t3.country, t4.country_code), 
                                             t1.ALIGNMENT_NAME,t1.MANAGER_ALIGNMENT_ID,  
                                             t1.EXTERNAL_ID_1)) AS semanticHashKey,                   
                         CONCAT_WS('_', t1.source_short, COALESCE(t2.country, t3.country, t4.country_code), t1.ALIGNMENT_ID) AS SalesTerritoryId,
                         t1.ALIGNMENT_ID AS SalesTerritorySrcId,
                         COALESCE(t2.country, t3.country, t4.country_code) AS Country,
                         t1.ALIGNMENT_NAME AS TerritoryName,
                         CONCAT(t1.source_short, '_', COALESCE(t2.country, t3.country, t4.country_code),'_', t1.MANAGER_ALIGNMENT_ID) AS ParentTerritoryId,
                         t1.MANAGER_ALIGNMENT_ID AS ParentTerritorySrcId,
                         t1.EXTERNAL_ID_1 AS ExternalId,
                         t1.Role AS TerritoryCategory,
                         t1.source AS Source,
                         --two country columns included for trouble shooting purposes
                         t2.country AS employee_country,
                         t3.country AS historic_country,
                         t1.date_id,
                         t1.Source_Filename AS SourceFile,
                         CURRENT_TIMESTAMP() AS ETLDate,
                         NULL AS DQ,
                         NULL AS DQR
                         
                   FROM dedup_salesforce_dim t1
                   --first use employee current attributes to determine country
                        LEFT JOIN dedup_employee t2
                               ON t1.Employee_id = t2.Employee_id
                              AND t1.date_id = t2.date_id
                 --else use sales territory first assignment as current country (vacant territories)
                        LEFT JOIN st_country t3
                               ON t1.ALIGNMENT_ID = t3.SalesTerritorySrcId
                              AND t2.country IS NULL
                 --Cross join needed for edge examples. some territories does not have employee_id
                 --that is why we need to assign each territory whole partition code
                 --for example, tenant 500073 has italy and greece, we will create every row of every country
                        CROSS JOIN (SELECT DISTINCT country_code, TENANT_ID from LAND_TENANT_COUNTRY_DIM) t4
                                ON t1.FILE_TENANT_ID = t4.TENANT_ID
                  WHERE COALESCE(t2.country, t3.country, t4.country_code) in $countries
                ) q 
        ) q2 WHERE rn = 1;

CREATE OR REPLACE TEMP VIEW startEnd AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging
GROUP BY hashKey

;

CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT
    t1.HashKey,
    SemanticHashKey,
    SalesTerritoryId,
    SalesTerritorySrcId,
    TerritoryName,
    ParentTerritoryId,
    ParentTerritorySrcId,
    ExternalId,
    StartDate,
    EndDate,
    TerritoryCategory,
    SourceFile,
    ETLDate,
    Source,
    Country,
    DQ,
    DQR
FROM startEnd t1
LEFT JOIN staging t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
