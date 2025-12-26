CREATE OR REPLACE TEMP VIEW staging_salesrep AS
SELECT
 sha1(CONCAT_WS('_', SalesRepSrcId, Username, LastName, FirstName, 
                        DisplayName, Email,Address, City, State, PostalCode, ExternalId, ExternalId2,
                        SalesRepStatus_LOV, SalesTeamName_LOV, SalesRepProfile_LOV,
                        ManagerSrcId, Country, Channel_LOV,
                        DATE_FORMAT(CAST(LastModifiedDate as TIMESTAMP), 'yyyyMMdd'))) AS hashKey,
--semantic hash key is everythin in hash key minus last modified date which is not needed to form analysis
 sha1(CONCAT_WS('_', SalesRepSrcId, Username, LastName, FirstName, 
                        DisplayName, Email,Address, City, State, PostalCode, ExternalId, ExternalId2,
                        SalesRepStatus_LOV, SalesTeamName_LOV, SalesRepProfile_LOV,
                        ManagerSrcId, Country, Channel_LOV
                        )) AS semanticHashKey,
*
FROM dedup_salesrep
;


CREATE OR REPLACE TEMP VIEW startEnd AS
--Use earliest last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey, DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM staging_salesrep
GROUP BY hashKey

;



--Join startEnd table to the last version of each record in dedup table (to create one record for each start/end combo)
--Make a join with sales_rep_histroy to identify territory country from salesrep id

--Where there are two records with same sales rep and start date it is caused by records that have conflicting attributes
--after rounding to nearest day, in these cases take the latest version of that record.
CREATE OR REPLACE TEMP VIEW merge_final AS
    SELECT * FROM (
    SELECT
        concat_ws("_",'$source',country,t2.SalesRepSrcId) AS SalesRepId,
        SalesRepSrcId,
        TerritoryType,
        Username,
        LastName,
        FirstName, 
        DisplayName,
        Email,
        Address, 
        City, 
        State, 
        PostalCode,
        ExternalId,
        ExternalId2,
        SalesRepStatus_LOV,
        SalesRepStatus,
        SalesTeamName_LOV,
        SalesTeamName,
        SalesRepProfile_LOV,
        SalesRepProfile,
        Channel_LOV,
        NULL AS Channel,
        concat('$source','_',country,'_', t2.ManagerSrcId) AS ManagerId,
        t2.ManagerSrcId,
       
        Country,
        StartDate,
        EndDate,
        CreatedDate,
        LastModifiedDate,
        Source_Filename AS SourceFile,
        t1.HashKey,
        semanticHashKey,
        CURRENT_TIMESTAMP() AS ETLDate,
        '$source' AS source,
        NULL AS DQ,
        NULL AS DQR,
        ROW_NUMBER() OVER (PARTITION BY SalesRepSrcId,Country, StartDate ORDER BY EndDate DESC) AS ROW_NUM
    FROM startEnd t1
    LEFT JOIN staging_salesrep t2
        ON t1.HashKey = t2.HashKey
        AND t1.EndDate = t2.DATE_ID
    WHERE country in $countries
    )
WHERE ROW_NUM=1