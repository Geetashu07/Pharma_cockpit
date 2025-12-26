create or replace temporary view dedup_country AS
SELECT * FROM (
Select
sha1(CountryCode) as HashKey,
    Continent, 
    CountryCode,
    Country,
    CountryCode3,
    UTCoffset,
    AltCountry,
    Region,
    SubRegion
FROM LAND_COUNTRY ) as x
