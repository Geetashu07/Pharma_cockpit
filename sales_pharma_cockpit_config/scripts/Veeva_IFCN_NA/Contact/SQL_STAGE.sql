create or replace temporary view staging_contact AS

SELECT 
concat('Veeva_IFCN_NA_',Country,'_', ExecPersonSrcId) as ExecPersonId,
ExecPersonSrcId,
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
Latitude,
Longitude,
Phone,
Fax,
HasOptedOutOfEmail,
HasOptedOutOfFax,
DoNotCall

FROM dedup_contact
where Country in $countries