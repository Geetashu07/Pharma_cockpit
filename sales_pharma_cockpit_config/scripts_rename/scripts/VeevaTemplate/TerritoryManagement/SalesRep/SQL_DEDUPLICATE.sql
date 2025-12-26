CREATE OR REPLACE TEMP VIEW dedup_salesrep AS
SELECT
*
FROM (
    SELECT
    Id AS SalesRepSrcId,
    null AS TerritoryType,
    Username,
    LastName,
    FirstName, 
    Name AS DisplayName,
    Email,
    Street AS Address,
    City,
    State,
    PostalCode,
    SMB_Alias_External_Id__c AS ExternalId,
    EmployeeNumber AS ExternalId2,
    IsActive AS SalesRepStatus_LOV,
    NULL AS SalesRepStatus,
    COALESCE(RB_Division__c,Division) AS SalesTeamName_LOV,
    NULL AS SalesTeamName,
    Profile_Name_vod__c AS SalesRepProfile_LOV,
    NULL AS SalesRepProfile,
    ManagerId AS ManagerSrcId,
    CASE WHEN RB_Line_of_Business__c != 'HCP' AND Country='Spain' THEN 'ES' ELSE Country END AS Country,
    RB_Line_of_Business__c as Channel_LOV,
    CreatedDate AS CreatedDate,
    LastModifiedDate,
    LastModifiedById,
    SystemModstamp,
    DATE_ID,
    Source_Filename,
    ROW_NUMBER() OVER (PARTITION BY  Id,  DATE_ID ORDER BY date_inserted DESC ) as row_num
    FROM $land_table
    )
WHERE row_num=1