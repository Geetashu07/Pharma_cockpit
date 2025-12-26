MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesRepHistory_2 AS TGT
USING merge_final AS SRC
ON TGT.SalesRepId=SRC.SalesRepId 
AND TGT.StartDate = SRC.StartDate
AND TGT.Source='$source' 
AND TGT.Country in $countries 
AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
TGT.TerritoryType = SRC.TerritoryType,
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
SalesRepId,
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
Channel,
ManagerId,
ManagerSrcId,
Country,
StartDate,
EndDate,
CreatedDate,
LastModifiedDate,
SourceFile,
HashKey,
semanticHashKey,
ETLDate,
source,
DQ,
DQR
)
VALUES
(SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.TerritoryType,
SRC.Username,
SRC.LastName,
SRC.FirstName,
SRC.DisplayName,
SRC.Email,
SRC.Address, 
SRC.City, 
SRC.State, 
SRC.PostalCode,
SRC.ExternalId,
SRC.ExternalId2,
SRC.SalesRepStatus_LOV,
SRC.SalesRepStatus,
SRC.SalesTeamName_LOV,
SRC.SalesTeamName,
SRC.SalesRepProfile_LOV,
SRC.SalesRepProfile,
SRC.Channel_LOV,
SRC.Channel,
SRC.ManagerId,
SRC.ManagerSrcId,
SRC.Country,
SRC.StartDate,
SRC.EndDate,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.SourceFile,
SRC.HashKey,
SRC.semanticHashKey,
SRC.ETLDate,
SRC.source,
SRC.DQ,
SRC.DQR)

;

--for records that have same id, we expect the end of one version of a record to be one day earlier
--than the subsqeuent version of that record.
--We know that startDates are accurate because they are based on last modified date.
--The query below will perform this clean operation, extenning end dates of versions in line with
--expectations detailed above.
CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,
hashkey, 
country
FROM (
       SELECT hashkey, -- to merge back in
       LAG(startDate, -1) OVER (PARTITION BY SalesRepSrcId ORDER BY startDate) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM $environment.sales_pharma_cockpit_gold.mart_SalesRepHistory_2 
       WHERE country IN $countries
       AND source ='$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL

;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesRepHistory_2 AS TGT
USING fix_end_dates AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate