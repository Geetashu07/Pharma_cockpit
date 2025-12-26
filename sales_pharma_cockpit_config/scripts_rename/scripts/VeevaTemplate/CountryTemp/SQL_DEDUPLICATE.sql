create or replace temporary view dedup_countrytemp AS
SELECT * FROM (
Select
    row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
    Id AS CountrySrcId,
    Alpha_2_Code_vod__c AS CountryName
FROM LAND_COUNTRYTEMP ) as x
WHERE ROWNUM = 1