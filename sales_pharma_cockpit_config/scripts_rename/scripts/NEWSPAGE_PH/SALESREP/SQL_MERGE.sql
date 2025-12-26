CREATE OR REPLACE TEMP VIEW merge_final 
AS 
SELECT
    SalesRepId,
    SalesRepSrcId,
    Username,
    LastName,
    FirstName, 
    DisplayName,
    Email,
    ExternalId,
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
    t1.StartDate,
    t1.EndDate,
    Source_Filename,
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
WHERE country in $countries;


MERGE INTO mart.SalesRepHistory_2 AS TGT
USING merge_final AS SRC
ON TGT.hashKey=SRC.hashKey 
AND TGT.Source='Newspage_PH' 
AND TGT.Country in $countries
AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
-- TGT.SalesRepStatus_LOV = SRC.SalesRepStatus_LOV,
-- TGT.SalesTeamName_LOV = SRC.SalesTeamName_LOV,
-- TGT.SalesRepProfile_LOV = SRC.SalesRepProfile_LOV,
-- TGT.Channel_LOV = SRC.Channel_LOV,
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
SalesRepId,
SalesRepSrcId,
Username,
LastName,
FirstName,
DisplayName,
Email,
ExternalId,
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
HashKey,
semanticHashKey,
ETLDate,
source,
DQ,
DQR,
ManualTeamOverride,
CreatedDate
)
VALUES
(SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.Username,
SRC.LastName,
SRC.FirstName,
SRC.DisplayName,
SRC.Email,
SRC.ExternalId,
SRC.SalesRepStatus_LOV,
SRC.SalesRepStatus,
SRC.SalesTeamName_LOV,
SRC.SalesTeamName,
SRC.SalesRepProfile_LOV,
SRC.SalesRepProfile,
SRC.ManagerSrcId,
SRC.Channel_LOV,
SRC.Channel,
SRC.ManagerId,
SRC.Country,
SRC.StartDate,
SRC.EndDate,
SRC.Source_Filename,
SRC.HashKey,
SRC.semanticHashKey,
SRC.ETLDate,
SRC.source,
SRC.DQ,
SRC.DQR,
SRC.ManualTeamOverride,
SRC.CreatedDate)