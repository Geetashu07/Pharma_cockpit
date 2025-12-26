CREATE OR REPLACE TEMP VIEW stage_acct AS
SELECT *,
    sha1(CONCAT_WS('_', AccountSrcId,Status_LOV, Classification_LOV, RecordTypeId,AccountFormat,SAPPlanTo,TotalBirthsAnnually,PercentBFforTotalBirth,PercentFFforTotalBirth,isDeleted,LEFT(LastModifiedDate,10) )) AS hashKey,
    sha1(CONCAT_WS('_', AccountSrcId,Status_LOV, Classification_LOV, RecordTypeId,AccountFormat,SAPPlanTo,TotalBirthsAnnually,PercentBFforTotalBirth,PercentFFforTotalBirth,isDeleted))  AS semanticHashKey
FROM dedup_Account
;

--For each unique record (hash key) determine the  latest date the record can be found in archive (for end date)
--use the earliest lastmodified date for start date of record (earliest because sometimes a record has lastmodified
--date updated without any of the columns used to create hash key changing)

CREATE OR REPLACE TEMP VIEW startEnd AS
--Use last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey,DATE_FORMAT(CAST(MIN(lastmodifieddate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM stage_acct
GROUP BY hashKey

;


create or replace temporary view staging_1 as    
select   


concat('$source','_',Country,'_', AccountSrcId) as AccountId,
concat('$source','_',Country,'_', ExecAccountSrcId) as ExecAccountId,
cast('$source' as STRING) as Source,
current_timestamp as ETLDate,
AccountSrcId,
ExecAccountSrcId,
ManualMapId,
IntelligentMapId,
IntelligentMapLastUpd,
concat('$source','_',Country,'_', AccountSrcId) as StraightThroughMapId,
Country,
SourceFile,
IsDeleted,
CreatedDate,
SystemModStampKey,
LastModifiedDate,
SAPPlanTo,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
OnekeyId,
RecordTypeId,
AccountFormat,
--TradeType_LOV,
TotalBirthsAnnually,
-- TotalPretermBirthsAnnually,
-- TotalTermBirthsAnnually,
PercentBFforTotalBirth,
PercentFFforTotalBirth,
CoverageMethod,
coalesce(Classification_LOV,'Unclassified') as Classification_LOV,
DegreeOfFreedom,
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
VisionStoreTarget,
VisionStoreCategory,
IsVisionStore,
Channel,
Channel_LOV,
VisitFrequency,
NielsenClassification,
Contract,
ContractStartDate,
ContractEndDate,
ContractStatus,
OrderProcedure,
RBPreferredChannelName,
coalesce(Classification,'Unclassified') as Classification,
AccountType,
Status,
TradeType,
DQ,
DQR,
HashKey,
semanticHashKey,
DATE_ID
FROM stage_acct
where Country in $countries;






--Join startEnd table to the last version of each record in dedup table (to create one record for each start/end combo)
--Make a join with sales_rep_histroy to identify territory country from salesrep id
CREATE OR REPLACE TEMP VIEW merge_final_pre AS
Select * from (
    Select 
    t2.AccountId,
    t2.ExecAccountId,
    t2.AccountSrcId,
    t2.ExecAccountSrcId,
    t2.ManualMapId,
    t2.IntelligentMapId,
    t2.IntelligentMapLastUpd,
    t2.StraightThroughMapId,
    t2.Country,
    t2.Source,
    t2.SourceFile,
    t2.IsDeleted,
    t2.CreatedDate,
    t2.SystemModStampKey,
    t2.LastModifiedDate,
    t2.ETLDate,
    t2.SAPPlanTo,
    t2.ExternalId1,
    t2.ExternalId2,
    t2.ExternalId3,
    t2.ExternalId4,
    t2.ExternalId5,
    t2.OnekeyId,
    t2.AccountFormat,
    -- t2.TradeType_LOV,
    t2.TotalBirthsAnnually,
    -- t2.TotalPretermBirthsAnnually,
    -- t2.TotalTermBirthsAnnually,
    t2.PercentBFforTotalBirth,
    t2.PercentFFforTotalBirth,
    t2.CoverageMethod,
    t2.Classification_LOV,
    t2.DegreeOfFreedom,
    t2.Status_LOV,
    t2.Name,
    t2.ChainName,
    t2.BuildingName,
    t2.AddressLine1,
    t2.AddressLine2,
    t2.AddressLine3,
    t2.City,
    t2.Brick,
    t2.PostalCode,
    t2.State,
    t2.Region,
    t2.Longitude,
    t2.Latitude,
    t2.Website,
    t2.Phone,
    t2.VisionStoreTarget,
    t2.VisionStoreCategory,
    t2.IsVisionStore,
    t2.Channel,
    t2.Channel_LOV,
    t2.VisitFrequency,
    t2.NielsenClassification,
    t2.Contract,
    t2.ContractStartDate,
    t2.ContractEndDate,
    t2.ContractStatus,
    t2.OrderProcedure,
    t2.RBPreferredChannelName,
    b.Name AS AccountType_LOV,
    t2.Classification,
    t2.Status,
    t2.TradeType,
    t2.AccountType,
    t2.DQ,
    t2.DQR,
    t1.HashKey,
    semanticHashKey,
    StartDate,
    EndDate,
    row_number() OVER (PARTITION BY t2.ExecAccountId, StartDate ORDER BY SourceFile desc) as row_num  

    FROM startEnd t1
    LEFT JOIN staging_1 t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
    left join staging_recordtype as b on t2.RecordTypeId=b.Id
    WHERE t2.country in $countries   
)
where row_num = 1;


CREATE OR REPLACE TEMP VIEW merge_final AS
Select * from
(select 
AccountId,
ExecAccountId,
AccountSrcId,
ExecAccountSrcId,
ManualMapId,
IntelligentMapId,
IntelligentMapLastUpd,
StraightThroughMapId,
Country,
Source,
SourceFile,
IsDeleted,
CreatedDate,
SystemModStampKey,
LastModifiedDate,
ETLDate,
SAPPlanTo,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
OnekeyId,
AccountFormat,
TotalBirthsAnnually,
-- TotalPretermBirthsAnnually,
-- TotalTermBirthsAnnually,
PercentBFforTotalBirth,
PercentFFforTotalBirth,
CoverageMethod,
Classification_LOV,
DegreeOfFreedom,
null AS DistributorChannel,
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
VisionStoreTarget,
VisionStoreCategory,
IsVisionStore,
Channel,
Channel_LOV,
VisitFrequency,
NielsenClassification,
Contract,
ContractStartDate,
ContractEndDate,
ContractStatus,
OrderProcedure,
RBPreferredChannelName,
null as StoreSize,
AccountType_LOV,
Classification,
Status,
TradeType,
AccountType,
DQ,
DQR,
HashKey,
semanticHashKey,
StartDate,
EndDate,
row_number() OVER (PARTITION BY semanticHashKey ORDER BY LastmodifiedDate desc, endDate desc) as row_num  
from merge_final_pre 
)
where row_num=1