create or replace temporary view staging_DIM_IMSHC_CUSTOMER_ACC as    
select    
    sha1(CONCAT_WS('_', CUSTOMER_KEY,CUSTOMER_TYPE , ACTIVE_FLAG, trim(CUSTOMER_CLASSIFICATION))) AS account_hashKey, 
    sha1(CONCAT_WS('_', CUSTOMER_KEY,CUSTOMER_TYPE , ACTIVE_FLAG )) AS person_hashKey, 
    concat_ws('_','Cegedim', COALESCE(trim(COUNTRY),'Unknown'), CUSTOMER_KEY) as ExecAccountId,
    CUSTOMER_KEY as ExecAccountSrcId,
    CASE WHEN CUSTOMER_TYPE in ('PRES','NPRS') THEN True
    ELSE False
    END as IsPerson,
        null as AccountId,
    null as OwnerId,
    null as OwnerSrcId,
    CASE WHEN TENANT_ID = 500032 THEN 'RU' ELSE
    COALESCE(trim(COUNTRY),'Unknown') END as Country,
    'Cegedim 46 File' as Source,
    SOURCEFILE as SourceFile,
    False as IsDeleted,
    DATE_ID,
    NULL as CreatedDate,
    NULL as LastModifiedDate,
    current_timestamp() as ETLDate,
    CASE WHEN TENANT_ID = 500073 THEN replace(EXTERNAL_ID_1,'I4','') ELSE EXTERNAL_ID_1 END as ExternalId1,
    EXTERNAL_CUSTOMER_ID as ExternalId2,
    EXTERNAL_ID_3 as ExternalId3,
    EXTERNAL_ID_4 as ExternalId4,
    EXTERNAL_ID_5 as ExternalId5,
    EXTERNAL_ID_14 as ExternalId14,
    ONEKEY_ID as OnekeyId,
    CUSTOMER_TYPE as AccountType_LOV,
    NULL as AccountType,
    CUSTOMER_TYPE as PersonType_LOV,
    NULL as PersonType,    
    NULL as AccountSubType,
    CUSTOMER_TYPE as TradeType_LOV,
    NULL as TradeType,
    cast(null as STRING) as TotalBirthsAnnually,
    cast(null as STRING) as TotalPretermBirthsAnnually,
    cast(null as STRING) as TotalTermBirthsAnnually,
    cast(null as STRING) as PercentBFforTotalBirth,
    cast(null as STRING) as PercentFFforTotalBirth,
    null as CoverageMethod,
   trim(CUSTOMER_CLASSIFICATION) AS  Classification_LOV,
    NULL as Classification,
      
    null as DegreeOfFreedom,
    ACTIVE_FLAG as Status_LOV,
    NULL as Status,
    NAME as Name,
    LAST_NAME as LastName,
    FIRST_NAME as FirstName,
    null as FormattedName,
    CHAIN_NAME as ChainName,    
    BUILDING_NAME as BuildingName,
    LINE_ADDRESS_1 as AddressLine1,
    LINE_ADDRESS_2 as AddressLine2,
    LINE_ADDRESS_3 as AddressLine3,
    CITY as City,
    BRICK_1 as Brick,
    POSTAL_CODE as PostalCode,
    STATE as State,
    REGION as Region,
    LONGITUDE as Longitude,
    LATITUDE as Latitude,
    null as Website,
    null as Phone,
    null as VisionStoreTarget,
    null as VisionStoreCategory,
    null as IsVisionStore,
    CUSTOMER_TYPE as Channel_LOV,
    null as Channel,
    null as VisitFrequency,
    null as NielsenClassification,
    SIGNED_CONTRACT as Contract,
    CONTRACT_START_DATE as ContractStartDate,
    CONTRACT_END_DATE as ContractEndDate,
    null as ContractStatus,
    null as OrderProcedure,
    PRIMARY_MEDICAL_SPECIALTY as PrimaryMedicalSpecialty_LOV,
    NULL as PrimaryMedicalSpecialty,
    SECONDARY_MEDICAL_SPECIALTY  as SecondaryMedicalSpecialty_LOV,
    NULL  as SecondaryMedicalSpecialty,
    NULL AS HCPPersona,
    cast(null as STRING) as Email,   
    SUFFIX_NAME as SuffixName,
    cast(null as STRING) as Salutation,
    HCP_POTENTIAL as Potential,
    HCP_ADVOCACY_LEVEL as AdvocacyLevel,
    HCP_ROLE as PersonRole_LOV,
    NULL as PersonRole,
    COALESCE(HCP_SPECIALTY_RB, PRIMARY_MEDICAL_SPECIALTY) as ReportingSpecialty_LOV,
    cast(null as STRING) as ReportingSpecialty,
    HCP_SPECIALTY_ONEKEY as OnekeySpecialty,   
    cast(null as STRING) as HasOptedOutOfEmail,
    cast(null as STRING) as HasOptedOutOfFax,
    cast(null as STRING) as DoNotCall,    
    cast(null as STRING) as PreferredCommunicationChannel,
     cast(null as STRING) as  SAPPlanTo 

FROM dedup_DIM_IMSHC_CUSTOMER_ACC
WHERE ROWNUM = 1 
AND COUNTRY  in $countries

;


--account
create or replace temporary view staging_account as    
select    
    c.*,
    cr.DEGREE_OF_FREEDOM as DegreeOfFreedom_LOV,
    cast(null as STRING) as ManualMapId,
	cast(null as STRING) as IntelligentMapId,
	cast(null as TIMESTAMP) as IntelligentMapLastUpd,
	c.ExecAccountId as StraightThroughMapId
FROM staging_DIM_IMSHC_CUSTOMER_ACC c
left join staging_DIM_IMSHC_CUSTOMER_RATING as cr on cr.ID = concat_ws('_','Cegedim', c.ExecAccountSrcId)
WHERE c.IsPerson = FALSE   ;

create or replace temporary view staging_Person as    
select    
cast(null as STRING) as ManualMapId,
	cast(null as STRING) as IntelligentMapId,
	cast(null as TIMESTAMP) as IntelligentMapLastUpd,
	c.ExecAccountId as StraightThroughMapId,
    c.*
FROM staging_DIM_IMSHC_CUSTOMER_ACC c
WHERE c.IsPerson = TRUE;




CREATE OR REPLACE TEMP VIEW startEnd_account AS
--Use min last modified date to determine start of record, last time it was visible to determine end
SELECT account_hashKey AS HashKey, MIN(DATE_ID) AS StartDate, MAX(DATE_ID)  AS EndDate
FROM staging_account
GROUP BY account_hashKey
;

CREATE OR REPLACE TEMP VIEW startEnd_person AS
--Use min last modified date to determine start of record, last time it was visible to determine end
SELECT person_hashKey AS HashKey, MIN(DATE_ID) AS StartDate, MAX(DATE_ID)  AS EndDate
FROM staging_Person
GROUP BY person_hashKey
;


CREATE OR REPLACE TEMP VIEW merge_final_account AS 
select * from (

select
ExecAccountId AS AccountId, 
ExecAccountId,
ExecAccountSrcId as AccountSrcId, 
ExecAccountSrcId,
Country, 
Source, 	
SourceFile,
StartDate,
EndDate, 
t1.HashKey,
IsDeleted, 
DATE_ID,
CreatedDate, 
ManualMapId,
IntelligentMapId,
IntelligentMapLastUpd,
StraightThroughMapId,
date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd') AS LastModifiedDate, 
ETLDate, 
ExternalId1,	
ExternalId2, 
ExternalId3, 
ExternalId4, 
ExternalId5, 
ExternalId14, 
OnekeyId, 
AccountType_LOV, 
AccountType, 
AccountSubType, 
TradeType_LOV, 
TradeType, 
TotalBirthsAnnually,
TotalPretermBirthsAnnually,
TotalTermBirthsAnnually,
PercentBFforTotalBirth,
PercentFFforTotalBirth,
CoverageMethod, 
Classification_LOV, 
Classification, 
DegreeOfFreedom, 
DegreeOfFreedom_LOV, 
Status, 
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
PreferredCommunicationChannel as RBPreferredChannelName, 
SAPPlanTo,
null as DQ,
null as DQR,
ROW_NUMBER() OVER (PARTITION BY execaccountid ORDER BY StartDate DESC) rn 

FROM startEnd_account t1
LEFT JOIN staging_Account t2
    ON t1.HashKey = t2.account_HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries
) q
where rn = 1



;
CREATE OR REPLACE TEMP VIEW merge_final_person AS 
select
Hashkey,
ExecAccountId AS PersonId, 
ExecAccountSrcId as PersonSrcId, 
StartDate,
EndDate,
PersonType_LOV,
PersonType,
PersonRole_LOV as PersonSubType,
--PersonRole,
PrimaryMedicalSpecialty_LOV,
PrimaryMedicalSpecialty,
SecondaryMedicalSpecialty_LOV,
SecondaryMedicalSpecialty,
Status_LOV,
Status,
Classification_LOV,
Classification,
SourceFile,
IsDeleted,
CASE WHEN LastName is null THEN cast(null as STRING) ELSE '[REDACTED]' END as LastName,
CASE WHEN FirstName is null THEN cast(null as STRING) ELSE '[REDACTED]' END as FirstName,
Salutation,
FormattedName,
HCPPersona,
Potential,
AdvocacyLevel,
CoverageMethod,
SuffixName,
AddressLine1,
AddressLine2,
AddressLine3,
Brick,
Region,
City,
State,
PostalCode,
Latitude,
Longitude,
VisitFrequency,
ReportingSpecialty,
ReportingSpecialty_LOV,
OnekeySpecialty,
Country,
OnekeyId,
Phone,
Email,
HasOptedOutOfEmail,
HasOptedOutOfFax,
DoNotCall,
CreatedDate,
LastModifiedDate,
ETLDate,
Source,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
PreferredCommunicationChannel,
NULL AS DQ,
NULL AS DQR 

FROM startEnd_person t1
LEFT JOIN staging_person t2
    ON t1.HashKey = t2.person_HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries