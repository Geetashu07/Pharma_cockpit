create or replace temporary view dedup_address AS
SELECT
* FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename as SourceFile,
Id as AddressSrcId,
Account_vod__c as AccountSrcId,
RecordTypeId,
IsDeleted,
Name as AddressLine1,
CreatedDate,
LastModifiedDate,
Address_line_2_vod__c as AddressLine2,
City_vod__c as City,
External_ID_vod__c as ExternalId1,
Phone_vod__c as Phone,
Fax_vod__c as Fax,
Shipping_vod__c as IsShipping,
Primary_vod__c as IsPrimary,
Billing_vod__c as IsBilling,
CASE WHEN Inactive_vod__c == 'false' THEN 'true' ELSE   'false' END  as Status, --RB_Active
UPPER(Country_vod__c) as Country,
Latitude_vod__c as Latitude,
Longitude_vod__c as Longitude,
Zip_vod__c as PostalCode,
Brick_vod__c as Brick,
State_vod__c as State,
Appt_Required_vod__c as IsApptRequired,
Best_Times_vod__c as BestTimes

	
FROM LAND_ADDRESS ) as x
WHERE ROWNUM=1