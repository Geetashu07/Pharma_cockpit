create or replace temporary view dedup_AccountTerritory AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id,DATE_ID) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as AccountTerritorySrcId, 
OwnerId, 
IsDeleted as IsDeleted, 
Name, 
CurrencyIsoCode, 
CreatedDate as CreatedDate,
CreatedById, 
LastModifiedDate as LastModifiedDate,
LastModifiedById,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey,
MayEdit,
IsLocked,
LastViewedDate,
LastReferencedDate,
Account_vod__c as ExecAccountSrcId,
External_ID_vod__c as ExternalId1,
Territory_vod__c as SalesTerritorySrcId,
Mobile_ID_vod__c as MobileId,
Territory_To_Add_vod__c as TerritoryToAdd,
Territory_to_Drop_vod__c as TerritoryToDrop,
RB_HCP_Country_Code__c as Country,
coalesce(RB_Line_of_Business__c,"Unknown") AS Channel_LOV,
Source_Filename as SourceFile,
NULL as DQ,
NULL as DQR


FROM LAND_AccountTerritory
) as x 

WHERE ROWNUM =1 
