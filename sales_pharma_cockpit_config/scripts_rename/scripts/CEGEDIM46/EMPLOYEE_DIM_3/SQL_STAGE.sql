CREATE OR REPLACE TEMP VIEW salesrep_latest_file AS --Latest assignment of INACTIVE SalesRep (this is for full reload with delete)
SELECT 
* 
FROM(
    SELECT
        ALIGNMENT_ID,
        TEAM_ID,
        EMPLOYEE_ID,
        ALIGNMENT_NAME,
        EXTERNAL_ID_1,
        STATUS,
        MANAGER_ALIGNMENT_ID,
        FILE_TENANT_ID,
        REPORT_LEVEL,
        ROLE,
        DISPLAY_NAME,
        TEAM_NAME,
        REGION_ID,
        date_id,
        Source_Filename,
        ROW_NUMBER() OVER (PARTITION BY EMPLOYEE_ID ORDER BY date_id DESC) AS row_n
    FROM
    dedup_salesforce_dim
)
WHERE 
  row_n = 1;

CREATE OR REPLACE TEMP VIEW salesrep_latest_mart AS --Latest assignment of INACTIVE SalesRep (this is for daily load)
SELECT 
* 
FROM(
    SELECT
        SalesRepSrcId,
        country,
        SalesRepProfile_LOV,
        Channel_LOV,
        SalesTeamName_LOV,
        startDate,
        ROW_NUMBER() OVER (PARTITION BY SalesRepSrcId ORDER BY startDate DESC) AS row_n
    FROM
      mart.salesrep_2
    WHERE 
      SalesRepProfile_LOV is not null 
      and Channel_LOV is not null
      and source = 'Cegedim 46 File'
      and country in $countries
)
WHERE 
  row_n = 1;



CREATE OR REPLACE TEMP VIEW staging_salesrep AS 
SELECT
-- sha1(CONCAT_WS('_', t1.EMPLOYEE_ID, t1.Country,t3.Employee_id,t2.Team_NAME, t1.STATUS,t1.EXTERNAL_ID_1,t1.EXTERNAL_ID_2,t1.DISPLAY_NAME,
--                     t1.FIRST_NAME,t1.Last_NAME,t1.EMAIL_ADDRESS, t1.date_id)) AS hashkey,
sha1(CONCAT_WS('_', t1.EMPLOYEE_ID, t1.Country,t3.Employee_id,t2.Team_NAME, t1.STATUS,t1.EXTERNAL_ID_1,t1.EXTERNAL_ID_2,t1.DISPLAY_NAME,
                    t1.FIRST_NAME,t1.Last_NAME,t1.EMAIL_ADDRESS)) AS hashkey,
sha1(CONCAT_WS('_', t1.EMPLOYEE_ID, t1.Country,t3.Employee_id,t2.Team_NAME, t1.STATUS,t1.EXTERNAL_ID_1,t1.EXTERNAL_ID_2,t1.DISPLAY_NAME,
                    t1.FIRST_NAME,t1.Last_NAME,t1.EMAIL_ADDRESS)) AS semanticHashKey,
CONCAT_WS('_', 'Cegedim', t1.country, t1.EMPLOYEE_ID) AS SalesRepId,
t1.EMPLOYEE_ID AS SalesRepSrcId, 
t1.Country,
CONCAT('Cegedim_', t1.country,'_' ,t3.EMPLOYEE_ID) AS ManagerId,
t3.Employee_id AS ManagerSrcId,
COALESCE(COALESCE(t2.TEAM_NAME,t4.TEAM_NAME),t5.Channel_LOV)  AS Channel_LOV,
NULL AS Channel,
t1.STATUS as SalesRepStatus_LOV,
NULL as SalesRepStatus,
COALESCE(COALESCE(t2.TEAM_NAME,t4.TEAM_NAME),t5.SalesTeamName_LOV)  as SalesTeamName_LOV,  
NULL as SalesTeamName,
COALESCE(COALESCE(t2.Role, t4.Role), t5.SalesRepProfile_LOV) as SalesRepProfile_LOV,
NULL AS SalesRepProfile,
t1.EXTERNAL_ID_1 AS ExternalId,
t1.EXTERNAL_ID_2 AS ExternalId2,
t1.DISPLAY_NAME AS DisplayName,
t1.FIRST_NAME AS FirstName,
t1.Last_NAME AS LastName,
t1.EMAIL_ADDRESS AS Email,
NULL AS ManualTeamOverride,
t1.DISPLAY_NAME AS UserName,
NULL AS CreatedDate, --views will back fill this to 2010 where it doesnt exist
'Cegedim 46 File' AS Source,
CURRENT_TIMESTAMP() AS ETLDate,
t1.Source_Filename AS SourceFile,
t1.date_id

FROM dedup_employee t1
LEFT JOIN dedup_salesforce_dim t2
ON t1.EMPLOYEE_ID = t2.EMPLOYEE_ID
AND t1.date_id = t2.date_id
LEFT JOIN dedup_salesforce_dim t3
ON t2.MANAGER_ALIGNMENT_ID = t3.ALIGNMENT_ID
AND t2.date_id = t3.date_id
LEFT JOIN salesrep_latest_file t4
ON t4.EMPLOYEE_ID = t1.EMPLOYEE_ID
LEFT JOIN salesrep_latest_mart t5
ON t5.SalesRepSrcId = t1.EMPLOYEE_ID
AND t5.country = t1.country

;

CREATE OR REPLACE TEMP VIEW startEnd AS
--Use min last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey, MIN(DATE_ID) AS StartDate, MAX(date_id)  AS EndDate
FROM staging_salesrep
GROUP BY hashKey

;

CREATE OR REPLACE TEMP VIEW merge_final AS 
SELECT
    SalesRepId,
    SalesRepSrcId,
    Username,
    LastName,
    FirstName, 
    DisplayName,
    Email,
    ExternalId,
    ExternalId2,
    SalesRepStatus_LOV,
    SalesRepStatus,
    SalesTeamName_LOV,
    SalesTeamName,
    SalesRepProfile_LOV,
    SalesRepProfile,
    ManagerSrcId,
    Channel_LOV,
    Channel,
    ManagerId,
    Country,
    StartDate,
    EndDate,
    SourceFile,
    t1.HashKey,
    SemanticHashKey,
    ETLDate,
    Source,
    CreatedDate,
    NULL AS DQ,
    NULL AS DQR,
    NULL AS ManualTeamOverride
FROM startEnd t1
LEFT JOIN staging_salesrep t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries