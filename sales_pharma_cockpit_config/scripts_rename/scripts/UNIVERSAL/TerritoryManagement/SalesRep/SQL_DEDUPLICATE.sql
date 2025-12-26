CREATE OR REPLACE TEMP VIEW dedup_salesrep AS
SELECT
*
FROM (
    SELECT
    TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
    null as TerritoryType,
    Username,
    LastName,
    FirstName, 
    DisplayName,
    Email,
    null as Address,
    null as City,
    null as State,
    null as PostalCode,
    ExternalId,
    NULL AS ExternalId2,
    SalesRepStatus AS SalesRepStatus_LOV,
    NULL AS SalesRepStatus,
    SalesTeamName AS SalesTeamName_LOV,
    NULL AS SalesTeamName,
    SalesRepProfile AS SalesRepProfile_LOV,
    NULL AS SalesRepProfile,
    ManagerSrcId AS ManagerSrcId,
    Country,
    Channel as Channel_LOV,
    CreatedDate,
    LastModifiedDate,
    NULL as LastModifiedById,
    NULL as SystemModstamp,
    SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as DATE_ID,
    Source_Filename,
    ROW_NUMBER() OVER (PARTITION BY TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')),  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) 
                       ORDER BY  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) DESC) AS rowNum
    FROM LAND_SalesRep
    )
WHERE rowNum=1;