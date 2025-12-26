MERGE INTO $environment.sales_pharma_cockpit_gold.mart_Medicalcountry as TRG
USING 
(select * from staging_country 
)
as SRC
ON TRG.HashKey = SRC.HashKey
WHEN MATCHED THEN UPDATE SET
    HashKey = SRC.HashKey,
    Continent = SRC.Continent , 
    CountryCode = SRC.CountryCode,
    Country = SRC.country,
    CountryCode3 = SRC.CountryCode3,
    UTCoffset = SRC.UTCoffset ,
    AltCountry = SRC.AltCountry,
    Region = SRC.Region,
    SubRegion = SRC.SubRegion

WHEN NOT MATCHED THEN INSERT (
    HashKey ,
    Continent, 
    CountryCode,
    Country,
    CountryCode3,
    UTCoffset,
    AltCountry,
    Region,
    SubRegion
    )
VALUES (
    SRC.HashKey ,
    SRC.Continent, 
    SRC.CountryCode,
    SRC.Country,
    SRC.CountryCode3,
    SRC.UTCoffset,
    SRC.AltCountry,
    SRC.Region,
    SRC.SubRegion
    )