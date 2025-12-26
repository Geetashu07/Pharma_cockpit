create or replace temporary view dedup_Account AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id,date_id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as AccountSrcId,
Id as ExecAccountSrcId,
cast(null as STRING) as ManualMapId,
cast(null as STRING) as IntelligentMapId,
cast(null as TIMESTAMP) as IntelligentMapLastUpd,
cast(null as STRING) as AccountId,
CASE WHEN US_Address_Count_MJN__c > 0 THEN 'US' 
     WHEN Canada_Address_Count_MJN__c > 0 THEN 'CA'
     ELSE null END as Country,
Source_Filename as SourceFile,
IsDeleted as IsDeleted,
CreatedDate as CreatedDate,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey,
LastModifiedDate as LastModifiedDate,
NULL as OnekeyId, --IMS_Number__c
External_ID_vod__c as ExternalId1,
Account_Identifier_vod__c as ExternalId2,
cast(null as STRING) as ExternalId3,
cast(null as STRING) as ExternalId4,
cast(null as STRING) as ExternalId5,
 CASE WHEN Inactive_mjn__c = 'false' THEN 'true' ELSE 'false' END as Status_LOV, --RB_Active__c
 NULL as Status,
Name,
cast(null as STRING) as BuildingName,
cast(null as STRING) as AddressLine2,
cast(null as STRING) as AddressLine3,
cast(null as STRING) as Region,
NULL as Brick, --Primary_Brick_QS__c
NULL as Classification_LOV, --RB_Segmentation__c
NULL AS AddressLine1, --Primary_Address_QS__c
PersonMailingCity as City, --Primary_City_QS__c
PersonMailingState as State, --Primary_State_QS__c
PersonMailingPostalCode as PostalCode, --Primary_Zip_Postal_code_QS__c 
cast(null as STRING) as ChainName,
TL_Account_Record_Type_mjn__c as TradeType_LOV,  --Account_Type__c
cast(null as STRING) as TotalBirthsAnnually,
cast(null as STRING) as TotalPretermBirthsAnnually,
cast(null as STRING) as TotalTermBirthsAnnually,
cast(null as STRING) as PercentBFforTotalBirth,
cast(null as STRING) as PercentFFforTotalBirth,
RecordTypeId,
NULL as AccountFormat, --RB_Subtype__c
Phone as Phone,
Website as Website,
cast(null as STRING) as CoverageMethod,
cast(null as STRING) as DegreeOfFreedom,
cast(null as STRING) as DegreeOfFreedom_LOV,
cast(null as STRING) as VisionStoreTarget,
cast(null as STRING) as VisionStoreCategory,
cast(null as STRING) as IsVisionStore,
cast(null as STRING) as Channel,
TL_Account_Record_Type_mjn__c as Channel_LOV,
cast(null as STRING) as VisitFrequency,
cast(null as STRING) as NielsenClassification,
cast(null as STRING) as Contract,
cast(null as STRING) as ContractStartDate,
cast(null as STRING) as ContractEndDate,
cast(null as STRING) as ContractStatus,
cast(null as STRING) as OrderProcedure,
cast(null as STRING) as RBPreferredChannelName,
cast(null as STRING) as Latitude,
cast(null as STRING) as Longitude,
NULL as Classification, --RB_Segmentation__c
cast(null as STRING) as AccountType,
cast(null as STRING) as TradeType,
null as DQ,
null as DQR



FROM LAND_Account
where IsPersonAccount=False
) as x 

WHERE ROWNUM =1 