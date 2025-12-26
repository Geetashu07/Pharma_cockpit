MERGE INTO $environment.sales_pharma_cockpit_gold.mart_execaccount as TRG
USING 
(Select 

concat('Veeva_IFCN_NA_',c.Country,'_', a.ExecAccountSrcId) as ExecAccountId,
concat('Veeva_IFCN_NA_',c.Country,'_', a.AccountSrcId) as AccountId,
concat('Veeva_IFCN_NA_',c.Country,'_', a.ExecAccountSrcId) as StraightThroughMapId,

a.ExecAccountSrcId,
a.ManualMapId,
a.IntelligentMapId,
a.IntelligentMapLastUpd,
c.Country,
a.Source,
a.SourceFile,
a.IsDeleted,
a.CreatedDate,
a.LastModifiedDate,
a.ExternalId1,
a.ExternalId2,
a.ExternalId3,
a.ExternalId4,
a.ExternalId5,
a.OnekeyId,
coalesce(b.Name,"-1") as AccountType_LOV,
a.Status,
a.Name,
a.ChainName,
a.BuildingName,
a.AddressLine1,
a.AddressLine2,
a.AddressLine3,
a.City,
a.Brick,
a.PostalCode,
a.State,
a.Region,
a.ETLDate,
a.AccountType
from 
staging_execaccount as a left join staging_recordtype as b on a.RecordTypeId=b.Id
join ( 

Select * From
(Select  AccountSrcId, Source, Country,row_number() OVER (PARTITION BY (AccountSrcId) ORDER BY ETLDate DESC) as ROWNUM 
from $environment.sales_pharma_cockpit_gold.mart_Address)  
Where ROWNUM = 1) 

as c
on a.AccountSrcId =  c.AccountSrcId
 Where c.Source = 'Veeva_IFCN_NA' and  c.Country in $countries


) as SRC
ON TRG.ExecAccountSrcId = SRC.ExecAccountSrcId  and TRG.Source='Veeva_IFCN_NA' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ExecAccountId=SRC.ExecAccountId,
ExecAccountSrcId=SRC.ExecAccountSrcId,
AccountId=SRC.AccountId,
ManualMapId=SRC.ManualMapId,
IntelligentMapId=SRC.IntelligentMapId,
IntelligentMapLastUpd=SRC.IntelligentMapLastUpd,
StraightThroughMapId=SRC.StraightThroughMapId,
Country=SRC.Country,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
IsDeleted=SRC.IsDeleted,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
ETLDate=SRC.ETLDate,
ExternalId1=SRC.ExternalId1,
ExternalId2=SRC.ExternalId2,
ExternalId3=SRC.ExternalId3,
ExternalId4=SRC.ExternalId4,
ExternalId5=SRC.ExternalId5,
OnekeyId=SRC.OnekeyId,
AccountType=SRC.AccountType,
Status=SRC.Status,
Name=SRC.Name,
ChainName=SRC.ChainName,
BuildingName=SRC.BuildingName,
AddressLine1=SRC.AddressLine1,
AddressLine2=SRC.AddressLine2,
AddressLine3=SRC.AddressLine3,
City=SRC.City,
Brick=SRC.Brick,
PostalCode=SRC.PostalCode,
State=SRC.State,
Region=SRC.Region,
AccountType_LOV=SRC.AccountType_LOV


WHEN NOT MATCHED
THEN INSERT (
ExecAccountId,
ExecAccountSrcId,
AccountId,
ManualMapId,
IntelligentMapId,
IntelligentMapLastUpd,
StraightThroughMapId,
Country,
Source,
SourceFile,
IsDeleted,
CreatedDate,
LastModifiedDate,
ETLDate,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
OnekeyId,
AccountType,
Status,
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
AccountType_LOV,
DQ,
DQR

)
VALUES
(
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.AccountId,
SRC.ManualMapId,
SRC.IntelligentMapId,
SRC.IntelligentMapLastUpd,
SRC.StraightThroughMapId,
SRC.Country,
SRC.Source,
SRC.SourceFile,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ETLDate,
SRC.ExternalId1,
SRC.ExternalId2,
SRC.ExternalId3,
SRC.ExternalId4,
SRC.ExternalId5,
SRC.OnekeyId,
SRC.AccountType,
SRC.Status,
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
SRC.AccountType_LOV,
null,
null

)