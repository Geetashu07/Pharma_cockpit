CREATE OR REPLACE TEMP VIEW dedup_salesrep AS
SELECT
*
FROM (
 SELECT
    Id AS SalesRepSrcId,
    Territory_Type__c AS TerritoryType,
    Username,
    LastName,
    FirstName, 
    Name AS DisplayName,
    Email,
    Street AS Address,
    City,
    State,
    PostalCode,
    External_ID_mjn__c AS ExternalId,
    EmployeeNumber AS ExternalId2,
    IsActive AS SalesRepStatus_LOV,
    NULL AS SalesRepStatus,
    Division AS SalesTeamName_LOV,
    NULL AS SalesTeamName,
    Profile_Name_vod__c AS SalesRepProfile_LOV,
    NULL AS SalesRepProfile,
    ManagerId AS ManagerSrcId,
    Country,
    'Medical' as Channel_LOV,
    CreatedDate AS CreatedDate,
    LastModifiedDate,
    LastModifiedById,
    SystemModstamp,
    DATE_ID,
    Source_Filename,
    ROW_NUMBER() OVER (PARTITION BY  Id, DATE_ID ORDER BY date_inserted DESC ) as row_num
    FROM $land_table
    )
WHERE row_num=1