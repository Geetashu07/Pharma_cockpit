create or replace temporary view dedup_person_1 AS

SELECT * FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC, date_inserted desc) as ROWNUM,
Id as PersonSrcId,
Primary_Parent_vod__c as ParentAccountSrcId,
cast(null as STRING) as ManualMapId,
cast(null as STRING) as IntelligentMapId,
cast(null as TIMESTAMP) as IntelligentMapLastUpd,
cast(null as STRING) as PersonId,
IsDeleted as IsDeleted,
Specialty_1_vod__c as PrimaryMedicalSpecialty_LOV, --RB_Specialty_1__c
Specialty_2_vod__c as SecondaryMedicalSpecialty_LOV, --RB_Specialty_2__c
CA_MJN_Specialty__c as CA_MJN_Specialty__c, 
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
NULL as ThirdPartyKeyID, --IMS_Number__c 
External_ID_vod__c as ExternalId1,
cast(null as STRING) as ExternalId2,
cast(null as STRING) as ExternalId3,
cast(null as STRING) as ExternalId4,
cast(null as STRING) as ExternalId5,
CASE WHEN Inactive_mjn__c = 'false' THEN 'true' ELSE 'false' END as Status_LOV, --RB_Active__c
CASE WHEN Network_Account_Status__c = 'Active' THEN 'true'
WHEN Network_Account_Status__c = 'Inactive' THEN 'false' 
WHEN Network_Account_Status__c = 'Dead' THEN 'false'
WHEN Network_Account_Status__c = 'Closed' THEN 'false'
WHEN Network_Account_Status__c = 'Retired' THEN 'false'
--WHEN Network_Account_Status__c = 'null' THEN NULL
ELSE NULL
END as Network_Status_LOV,
Source_Filename as SourceFile,
cast(null as STRING) as SuffixName,
cast(null as STRING) as AddressLine2,
cast(null as STRING) as AddressLine3,
cast(null as STRING) as Region,
cast(null as STRING) as Brick,
cast(null as STRING) as PersonRole_LOV,
cast(null as STRING) as Potential,
cast(null as STRING) as AdvocacyLevel,
cast(null as STRING) as CoverageMethod,
Infant_Formula_Rating_MJN__c as Classification_LOV, --RB_Segmentation__c
cast(null as STRING) as VisitFrequency,
cast(null as STRING) as ReportingSpecialty,
Specialty_1_vod__c as ReportingSpecialty_LOV,
cast(null as STRING) as PhysicianRegistrationCode,
cast(null as STRING) as OnekeySpecialty,
cast(null as STRING) as LastName,
cast(null as STRING) as FirstName,
cast(null as STRING) as FormattedName,
cast(null as STRING) as Salutation,
stamp_CRC_Address_Line_1_MVN__c AS AddressLine1,
PersonMailingCity as City, --Primary_City_QS__c 
 PersonMailingState as State, --Primary_State_QS__c
PersonMailingPostalCode as PostalCode, --Primary_Zip_Postal_code_QS__c 
CASE WHEN US_Address_Count_MJN__c > 0 THEN 'US' 
     WHEN Canada_Address_Count_MJN__c > 0 THEN 'CA'
     ELSE null END as Country,
personEmail as Email,
cast(null as STRING) as SocialMediaID,
Phone as Phone,
cast(null as STRING) MobilePhone,
Fax as Fax,
PersonHasOptedOutOfEmail as HasOptedOutOfEmail,
PersonHasOptedOutOfFax as HasOptedOutOfFax,
PersonDoNotCall as DoNotCall,
cast(null as STRING) as Longitude,
cast(null as STRING) as Latitude,
NULL as PreferredCommunicationChannel,
NULL as Classification,
cast(null as STRING) as PersonRole,
cast(null as STRING) as PersonType,
Credentials_vod__c as PersonSubType,
cast(null as STRING) as PrimaryMedicalSpecialty,
cast(null as STRING) as SecondaryMedicalSpecialty,
cast(null as STRING) as Status,
RecordTypeId as RecordTypeId ,
Group_Account_Email__c as SecondaryEmail,
cast(null as STRING) as HealthClassification,
cast(null as STRING) as NutritionSegmentation,
cast(null as STRING) as HealthSegmentation,
DATE_ID
FROM $land_table
where IsPersonAccount=True
) as x 

WHERE ROWNUM =1 ;


create or replace temporary view dedup_person AS
select
PersonSrcId,
ParentAccountSrcId,
ManualMapId,
IntelligentMapId,
IntelligentMapLastUpd,
IsDeleted,
LastName,
FirstName,
FormattedName,
Salutation,
AddressLine1,
City,
State,
PostalCode,
Country,
Email,
SocialMediaID,
CASE WHEN Country = 'US' THEN PrimaryMedicalSpecialty_LOV ELSE CA_MJN_Specialty__c END as PrimaryMedicalSpecialty_LOV,
SecondaryMedicalSpecialty_LOV,
ThirdPartyKeyID,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
coalesce(Network_Status_LOV, Status_LOV)as Status_LOV,
CreatedDate,
LastModifiedDate,
SourceFile,
SuffixName,
Latitude,
Longitude,
Phone,
MobilePhone,
Fax,
HasOptedOutOfEmail,
HasOptedOutOfFax,
DoNotCall,
AddressLine2,
AddressLine3,
Region,
Brick,
ReportingSpecialty_LOV,
ReportingSpecialty,
PhysicianRegistrationCode,
OnekeySpecialty,
PersonRole_LOV,
Potential,
AdvocacyLevel,
CoverageMethod,
Classification_LOV,
VisitFrequency,
PreferredCommunicationChannel,
Classification,
PersonRole,
PersonType,
PersonSubType,
PrimaryMedicalSpecialty,
SecondaryMedicalSpecialty,
Status,
RecordTypeId,
SecondaryEmail,
HealthClassification,
NutritionSegmentation,
HealthSegmentation,
DATE_ID,
cast(null as STRING) as HCPPersona
from dedup_person_1
;