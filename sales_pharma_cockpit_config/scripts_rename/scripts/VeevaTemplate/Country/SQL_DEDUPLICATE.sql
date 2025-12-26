create or replace temporary view dedup_country AS
SELECT * FROM (
Select
    row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
    Id AS CountrySrcId,
    Name AS CountryName,
    CurrencyIsoCode AS CountryCurrency,
    CreatedDate AS CreatedDate,
    LastModifiedDate AS LastModifiedDate,
    CurrencyIsoCode AS CurrencyCode,
    cast(NULL as STRING) AS ManagementEntity,
    cast(NULL as STRING) AS ManagementEntityCode,
	cast(NULL as STRING) AS LegalEntityGroup,
    cast(NULL as STRING) AS BusinessAreaCode,
    cast(NULL as STRING) AS BusinessAreaName,
    cast(NULL as STRING) AS BusinessRegionCode,
    cast(NULL as STRING) AS BusinessRegionName,
    cast(NULL as STRING) AS GeographicalRegionCode,
    cast(NULL as STRING) AS GeographicalRegionName,    
    Alpha_2_Code_vod__c AS CountryCode,
    SystemModstamp AS SystemModstamp,
    Source_Filename as SourceFile
FROM LAND_COUNTRY ) as x
WHERE ROWNUM = 1