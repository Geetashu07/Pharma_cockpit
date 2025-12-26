CREATE or REPLACE TEMP VIEW merge_person_final
as 
Select p.*,
b.Name as PersonType_LOV
 from 
staging_person as p
left join staging_recordtype as b on p.RecordTypeId=b.Id
;
 
MERGE INTO mart.PersonHistory as TGT
USING merge_person_final as SRC
ON TGT.startDate=SRC.startDate 
AND tgt.PersonId=SRC.PersonId
AND TGT.Source='$source' 
AND TGT.Country in $countries 
AND TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.HashKey = SRC.HashKey,
TGT.semanticHashKey = SRC.semanticHashKey,
TGT.StartDate = SRC.StartDate,
TGT.EndDate = SRC.EndDate,
TGT.PersonType_LOV = SRC.PersonType_LOV,
TGT.PrimaryMedicalSpecialty_LOV = SRC.PrimaryMedicalSpecialty_LOV,
TGT.SecondaryMedicalSpecialty_LOV = SRC.SecondaryMedicalSpecialty_LOV,
TGT.Status_LOV = SRC.Status_LOV,
TGT.Classification_LOV = SRC.Classification_LOV,
TGT.SourceFile = SRC.SourceFile,
TGT.PersonId = SRC.PersonId,
TGT.PersonSrcId = SRC.PersonSrcId,
TGT.ParentAccountId = SRC.ParentAccountId,
TGT.ParentAccountSrcId = SRC.ParentAccountSrcId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.LastName = SRC.LastName,
TGT.Firstname = SRC.Firstname,
TGT.Salutation = SRC.Salutation,
TGT.FormattedName = SRC.FormattedName,
TGT.PersonType = SRC.PersonType,
TGT.PersonSubType = SRC.PersonSubType,
TGT.HCPPersona = SRC.HCPPersona,
TGT.Classification = SRC.Classification,
TGT.Status = SRC.Status,
TGT.SuffixName = SRC.SuffixName,
TGT.AddressLine2 = SRC.AddressLine2,
TGT.AddressLine3 = SRC.AddressLine3,
TGT.Brick = SRC.Brick,
TGT.Region = SRC.Region,
TGT.ReportingSpecialty = SRC.ReportingSpecialty,
TGT.ReportingSpecialty_LOV = SRC.ReportingSpecialty_LOV,
TGT.PhysicianRegistrationCode = SRC.PhysicianRegistrationCode,
TGT.PrimaryMedicalSpecialty = SRC.PrimaryMedicalSpecialty,
TGT.SecondaryMedicalSpecialty = SRC.SecondaryMedicalSpecialty,
TGT.AddressLine1 = SRC.AddressLine1,
TGT.City = SRC.City,
TGT.State = SRC.State,
TGT.PostalCode = SRC.PostalCode,
TGT.Country = SRC.Country,
TGT.Latitude = SRC.Latitude,
TGT.ThirdPartyKeyID = SRC.ThirdPartyKeyID,
TGT.Longitude = SRC.Longitude,
TGT.Phone = SRC.Phone,
TGT.MobilePhone = SRC.MobilePhone,
TGT.Email = SRC.Email,
TGT.HasOptedOutOfEmail = SRC.HasOptedOutOfEmail,
TGT.HasOptedOutOfFax = SRC.HasOptedOutOfFax,
TGT.DoNotCall = SRC.DoNotCall,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.Source = SRC.Source,
TGT.ETLDate = SRC.ETLDate,
TGT.ExternalId1 = SRC.ExternalId1,
TGT.ExternalId2 = SRC.ExternalId2,
TGT.PreferredCommunicationChannel = SRC.PreferredCommunicationChannel,
TGT.SecondaryEmail = SRC.SecondaryEmail,
TGT.HealthClassification = SRC.HealthClassification,
TGT.HealthSegmentation = SRC.HealthSegmentation,
TGT.NutritionSegmentation = SRC.NutritionSegmentation,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR
WHEN NOT MATCHED
THEN INSERT (
HashKey,
semanticHashKey,
StartDate,
EndDate,
PersonType_LOV,
--PersonRole_LOV,
PrimaryMedicalSpecialty_LOV,
SecondaryMedicalSpecialty_LOV,
Status_LOV,
Classification_LOV,
SourceFile,
PersonId,
PersonSrcId,
ParentAccountId,
ParentAccountSrcId,
IsDeleted,
LastName,
Firstname,
Salutation,
FormattedName,
PersonType,
PersonSubType,
--PersonRole,
HCPPersona,
--Potential,
--AdvocacyLevel,
--CoverageMethod,
Classification,
Status,
SuffixName,
AddressLine2,
AddressLine3,
Brick,
Region,
--VisitFrequency,
ReportingSpecialty,
ReportingSpecialty_LOV,
PhysicianRegistrationCode,
PrimaryMedicalSpecialty,
SecondaryMedicalSpecialty,
AddressLine1,
City,
State,
PostalCode,
Country,
Latitude,
ThirdPartyKeyID,
Longitude,
Phone,
MobilePhone,
Email,
SocialMediaID,
HasOptedOutOfEmail,
HasOptedOutOfFax,
DoNotCall,
CreatedDate,
LastModifiedDate,
Source,
ETLDate,
ExternalId1,
ExternalId2,
--ExternalId3,
--ExternalId4,
--ExternalId5,
PreferredCommunicationChannel,
SecondaryEmail,
HealthClassification,
HealthSegmentation,
NutritionSegmentation,
DQ,
DQR


)
VALUES
(
SRC.HashKey,
SRC.semanticHashKey,
SRC.StartDate,
SRC.EndDate,
SRC.PersonType_LOV,
--SRC.PersonRole_LOV,
SRC.PrimaryMedicalSpecialty_LOV,
SRC.SecondaryMedicalSpecialty_LOV,
SRC.Status_LOV,
SRC.Classification_LOV,
SRC.SourceFile,
SRC.PersonId,
SRC.PersonSrcId,
SRC.ParentAccountId,
SRC.ParentAccountSrcId,
SRC.IsDeleted,
SRC.LastName,
SRC.Firstname,
SRC.Salutation,
SRC.FormattedName,
SRC.PersonType,
SRC.PersonSubType,
--SRC.PersonRole,
SRC.HCPPersona,
--SRC.Potential,
--SRC.AdvocacyLevel,
--SRC.CoverageMethod,
SRC.Classification,
SRC.Status,
SRC.SuffixName,
SRC.AddressLine2,
SRC.AddressLine3,
SRC.Brick,
SRC.Region,
--SRC.VisitFrequency,
SRC.ReportingSpecialty,
SRC.ReportingSpecialty_LOV,
SRC.PhysicianRegistrationCode,
SRC.PrimaryMedicalSpecialty,
SRC.SecondaryMedicalSpecialty,
SRC.AddressLine1,
SRC.City,
SRC.State,
SRC.PostalCode,
SRC.Country,
SRC.Latitude,
SRC.ThirdPartyKeyID,
SRC.Longitude,
SRC.Phone,
SRC.MobilePhone,
SRC.Email,
SRC.SocialMediaID,
SRC.HasOptedOutOfEmail,
SRC.HasOptedOutOfFax,
SRC.DoNotCall,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Source,
SRC.ETLDate,
SRC.ExternalId1,
SRC.ExternalId2,
--SRC.ExternalId3,
--SRC.ExternalId4,
--SRC.ExternalId5,
SRC.PreferredCommunicationChannel,
SRC.SecondaryEmail,
SRC.HealthClassification,
SRC.HealthSegmentation,
SRC.NutritionSegmentation,
SRC.DQ,
SRC.DQR);



CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,startDate,PersonId,
hashkey, 
country
FROM (
       SELECT hashkey,startDate,PersonId, -- to merge back in
       LAG(startDate,-1) OVER (PARTITION BY PersonId ORDER BY StartDate ) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM mart.PersonHistory 
       WHERE country IN $countries
       AND source = '$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL
;



MERGE INTO mart.PersonHistory AS TGT
USING fix_end_dates AS SRC
ON TGT.startDate = SRC.startDate
AND TGT.country = SRC.country
AND TGT.PersonId = SRC.PersonId
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate
