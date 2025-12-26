create or replace temporary view dedup_contact AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
AccountId as ExecPersonSrcId,
LastName as LastName,
FirstName as FirstName,
Name as FormattedName,
Salutation, 
MailingStreet as AddressLine1,
MailingCity as City,
MailingState as State,
MailingPostalCode as PostalCode,
MailingCountry as Country,
Email as Email,
MailingLatitude as Latitude,
MailingLongitude as Longitude,
Phone,
Fax,
HasOptedOutOfEmail,
HasOptedOutOfFax,
DoNotCall

FROM LAND_contact
) as x

WHERE ROWNUM =1