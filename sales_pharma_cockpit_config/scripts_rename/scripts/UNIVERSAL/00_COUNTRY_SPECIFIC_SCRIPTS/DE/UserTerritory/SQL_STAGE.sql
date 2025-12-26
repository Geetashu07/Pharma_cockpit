--There is no need to join to salesterritory 
--UserTerritory is an joining table between SalesTerritory and SalesRep so it should only contain records which have both IDs.

CREATE OR REPLACE TEMP VIEW staging AS

SELECT sha1(CONCAT_WS('_', t1.ALIGNMENT_ID, COALESCE(t2.country), UPPER(s.ExternalId))) AS hashKey,
        CONCAT_WS('_', t1.source, t2.country, t1.ALIGNMENT_ID, UPPER(s.ExternalId)) AS UserTerritoryId,
        CONCAT_WS('_', t1.ALIGNMENT_ID, UPPER(s.ExternalId)) AS UserTerritorySrcId,
        CONCAT_WS('_', t1.source, COALESCE(t2.country), t1.ALIGNMENT_ID) AS SalesTerritoryId,
        t1.ALIGNMENT_ID AS SalesTerritorySrcId,
        CONCAT_WS('_', t1.source, t2.country, UPPER(s.ExternalId)) AS SalesRepId,
        UPPER(s.ExternalId) AS SalesRepSrcId,
        COALESCE(t2.country) AS Country,
        CASE WHEN t1.STATUS = 'ACTV' THEN true ELSE False END AS isActive,
        t1.source,
        --two country columns included for trouble shooting purposes
        t2.country AS employee_country,
        t1.date_id,
        t1.Source_Filename AS SourceFile,
        CURRENT_TIMESTAMP() AS ETLDate,
        NULL AS DQ,
        NULL AS DQR
        
FROM dedup_salesforce_dim t1
INNER JOIN (SELECT DISTINCT SalesRepSrcId, ExternalId
            FROM mart.salesrephistory_2
            WHERE source = 'Cegedim 46 File' and Country = 'DE' AND ExternalId IS NOT NULL) s ON t1.EMPLOYEE_ID = s.SalesRepSrcId
LEFT JOIN dedup_employee t2 ON t1.Employee_id = t2.Employee_id AND t1.date_id = t2.date_id
WHERE COALESCE(t2.country) in $countries;


CREATE OR REPLACE TEMP VIEW startEnd AS
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging
GROUP BY hashKey
;

CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT
    t1.HashKey,
    UserTerritoryId,
    UserTerritorySrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    SalesRepId,
    SalesRepSrcId,
    StartDate,
    EndDate,
    Country,
    isActive,
    Source,
    SourceFile,
    ETLDate,
    DQ,
    DQR
    FROM startEnd t1
LEFT JOIN staging t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID;