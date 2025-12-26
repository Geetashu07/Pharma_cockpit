create or replace temporary view dedup_execperson AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as ExecPersonSrcId,
cast(null as STRING) as ManualMapId,
cast(null as STRING) as IntelligentMapId,
cast(null as TIMESTAMP) as IntelligentMapLastUpd,
Id as PersonSrcId,
IsDeleted as IsDeleted,
Specialty_1_vod__c as PrimaryMedicalSpecialty_LOV, --RB_Specialty_1__c
Specialty_2_vod__c as SecondaryMedicalSpecialty_LOV, --RB_Specialty_2__c
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
NULL as OnekeyId, --IMS_Number__c
External_ID_vod__c as ExternalId1,
'[REDACTED]' as ExternalId2,
cast(null as STRING) as ExternalId3,
cast(null as STRING) as ExternalId4,
cast(null as STRING) as ExternalId5,
 CASE WHEN Inactive_mjn__c = 'false' THEN 'true' ELSE 'false' END as Status, --RB_Active__c
Source_Filename as SourceFile,
'[REDACTED]' as SuffixName,
'[REDACTED]' as AddressLine2,
'[REDACTED]' as AddressLine3,
cast(null as STRING) as Region,
'[REDACTED]' as Brick,
cast(null as STRING) as PersonType,
cast(null as STRING) as PersonRole,
cast(null as STRING) as Potential,
cast(null as STRING) as AdvocacyLevel,
cast(null as STRING) as CoverageMethod,
NULL as Classification, --RB_Segmentation__c
cast(null as STRING) as VisitFrequency,
cast(null as STRING) as RBSpecialty,
cast(null as STRING) as OnekeySpecialty,
'[REDACTED]' as LastName,
'[REDACTED]' as FirstName,
'[REDACTED]' as FormattedName,
'[REDACTED]' as Salutation,
'[REDACTED]' AS AddressLine1,
PersonMailingCity as City, --Primary_City_QS__c 
PersonMailingState as State, --Primary_State_QS__c 
PersonMailingPostalCode as PostalCode, --Primary_Zip_Postal_code_QS__c 
CASE WHEN US_Address_Count_MJN__c > 0 THEN 'US' 
     WHEN Canada_Address_Count_MJN__c > 0 THEN 'CA'
     ELSE null END as Country,
'[REDACTED]' as Email,
'[REDACTED]' as Phone,
'[REDACTED]' as Fax,
PersonHasOptedOutOfEmail as HasOptedOutOfEmail,
PersonHasOptedOutOfFax as HasOptedOutOfFax,
PersonDoNotCall as DoNotCall,
'[REDACTED]' as Longitude,
'[REDACTED]' as Latitude,
cast(NULL as STRING) AS PrimaryMedicalSpecialty,
cast(NULL as STRING) as SecondaryMedicalSpecialty
FROM LAND_execperson
where IsPersonAccount=True
) as x 

WHERE ROWNUM =1 