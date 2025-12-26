MERGE INTO $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2 AS TGT
USING merge_final AS SRC
ON TGT.ExecAccountId=SRC.ExecAccountId 
AND TGT.StartDate = SRC.StartDate
AND TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.AccountId = SRC.AccountId,
TGT.ExecAccountId = SRC.ExecAccountId,
TGT.AccountSrcId = SRC.AccountSrcId,
TGT.ExecAccountSrcId = SRC.ExecAccountSrcId,
TGT.IntelligentMapId = SRC.IntelligentMapId,
TGT.IntelligentMapLastUpd = SRC.IntelligentMapLastUpd,
TGT.StraightThroughMapId = SRC.StraightThroughMapId,
TGT.Country = SRC.Country,
TGT.Source = SRC.Source,
TGT.SourceFile = SRC.SourceFile,
TGT.IsDeleted = SRC.IsDeleted,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.ETLDate = SRC.ETLDate,
TGT.SAPPlanTo = SRC.SAPPlanTo,
TGT.ExternalId1 = SRC.ExternalId1,
TGT.ExternalId2 = SRC.ExternalId2,
TGT.ExternalId3 = SRC.ExternalId3,
TGT.ExternalId4 = SRC.ExternalId4,
TGT.ExternalId5 = SRC.ExternalId5,
TGT.ManualMapId = SRC.ManualMapId,
TGT.CoverageMethod = SRC.CoverageMethod,
TGT.DegreeOfFreedom = SRC.DegreeOfFreedom,
TGT.OrderProcedure = SRC.OrderProcedure,
TGT.OnekeyId = SRC.OnekeyId,
TGT.TotalBirthsAnnually = SRC.TotalBirthsAnnually,
-- TGT.TotalPretermBirthsAnnually = SRC.TotalPretermBirthsAnnually,
-- TGT.TotalTermBirthsAnnually = SRC.TotalTermBirthsAnnually,
TGT.PercentBFforTotalBirth = SRC.PercentBFforTotalBirth,
TGT.PercentFFforTotalBirth = SRC.PercentFFforTotalBirth,
TGT.Classification_LOV = SRC.Classification_LOV,
TGT.DistributorChannel = SRC.DistributorChannel,
TGT.Status_LOV = SRC.Status_LOV,
TGT.Name = SRC.Name,
TGT.ChainName = SRC.ChainName,
TGT.BuildingName = SRC.BuildingName,
TGT.AddressLine1 = SRC.AddressLine1,
TGT.AddressLine2 = SRC.AddressLine2,
TGT.AddressLine3 = SRC.AddressLine3,
TGT.City = SRC.City,
TGT.Brick = SRC.Brick,
TGT.PostalCode = SRC.PostalCode,
TGT.State = SRC.State,
TGT.Region = SRC.Region,
TGT.Longitude = SRC.Longitude,
TGT.Latitude = SRC.Latitude,
TGT.Website = SRC.Website,
TGT.Phone = SRC.Phone,
TGT.Contract = SRC.Contract,
TGT.ContractStartDate = SRC.ContractStartDate,
TGT.ContractStatus = SRC.ContractStatus,
TGT.AccountType_LOV = SRC.AccountType_LOV,
TGT.Classification = SRC.Classification,
TGT.Status = SRC.Status,
TGT.StoreSize = SRC.StoreSize,
TGT.AccountType = SRC.AccountType,
TGT.StartDate = SRC.StartDate,
TGT.EndDate = SRC.EndDate,
TGT.HashKey = SRC.HashKey,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR
--If hash key new insert
WHEN NOT MATCHED THEN INSERT 
( 
AccountId,
ExecAccountId,
AccountSrcId,
ExecAccountSrcId,
IntelligentMapId,
IntelligentMapLastUpd,
StraightThroughMapId,
Country,
Source,
SourceFile,
IsDeleted,
CreatedDate,
--SystemModStampKey,
LastModifiedDate,
ETLDate,
SAPPlanTo,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
ManualMapId,
CoverageMethod ,
DegreeOfFreedom,
DistributorChannel,
OrderProcedure,
OnekeyId,
AccountSubType,
--TradeType_LOV,
TotalBirthsAnnually,
-- TotalPretermBirthsAnnually,
-- TotalTermBirthsAnnually,
PercentBFforTotalBirth,
PercentFFforTotalBirth,
Classification_LOV,
Status_LOV,
Name,
ChainName,
BuildingName,
AddressLine1,
AddressLine2,
AddressLine3,
City,
Brick,
PostalCode,
State,
Region,
Longitude,
Latitude,
Website,
Phone,
Contract,
ContractStartDate,
ContractStatus,
AccountType_LOV,
Classification,
Status,
StoreSize,
--TradeType,
AccountType,
StartDate,
EndDate,
HashKey,
semanticHashKey,
DQ,
DQR


)
VALUES
(

SRC.AccountId,
SRC.ExecAccountId,
SRC.AccountSrcId,
SRC.ExecAccountSrcId,
SRC.IntelligentMapId,
SRC.IntelligentMapLastUpd,
SRC.StraightThroughMapId,
SRC.Country,
SRC.Source,
SRC.SourceFile,
SRC.IsDeleted,
SRC.CreatedDate,
--SRC.SystemModStampKey,
SRC.LastModifiedDate,
SRC.ETLDate,
SRC.SAPPlanTo,
SRC.ExternalId1,
SRC.ExternalId2,
SRC.ExternalId3,
SRC.ExternalId4,
SRC.ExternalId5,
SRC.ManualMapId,
SRC.CoverageMethod ,
SRC.DegreeOfFreedom,
SRC.DistributorChannel,
SRC.OrderProcedure,
SRC.OnekeyId,
SRC.AccountFormat,
--SRC.TradeType_LOV,
SRC.TotalBirthsAnnually,
-- SRC.TotalPretermBirthsAnnually,
-- SRC.TotalTermBirthsAnnually,
SRC.PercentBFforTotalBirth,
SRC.PercentFFforTotalBirth,
SRC.Classification_LOV,
SRC.Status_LOV,
SRC.Name,
SRC.ChainName,
SRC.BuildingName,
SRC.AddressLine1,
SRC.AddressLine2,
SRC.AddressLine3,
SRC.City,
SRC.Brick,
SRC.PostalCode,
SRC.State,
SRC.Region,
SRC.Longitude,
SRC.Latitude,
SRC.Website,
SRC.Phone,
SRC.Contract,
SRC.ContractStartDate,
SRC.ContractStatus,
SRC.AccountType_LOV,
SRC.Classification,
SRC.Status,
SRC.StoreSize,
--SRC.TradeType,
SRC.AccountType,
SRC.StartDate,
SRC.EndDate,
SRC.HashKey,
SRC.semanticHashKey,
SRC.DQ,
SRC.DQR


);

--for records that have same id, we expect the end of one version of a record to be one day earlier
--than the subsqeuent version of that record.
--We know that startDates are accurate because they are based on last modified date.
--The query below will perform this clean operation, altering end dates of versions in line with
--expectations detailed above.
CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,
hashkey, 
country
FROM (
       SELECT hashkey, -- to merge back in
       LAG(startDate, -1) OVER (PARTITION BY ExecAccountId ORDER BY LastModifiedDate) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2 
       WHERE country IN $countries
       AND source ='$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL

;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2 AS TGT
USING (select * from (
select *, row_number() OVER (PARTITION BY hashkey ORDER BY newendDate desc) as row_num from fix_end_dates)
where row_num = 1) AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate