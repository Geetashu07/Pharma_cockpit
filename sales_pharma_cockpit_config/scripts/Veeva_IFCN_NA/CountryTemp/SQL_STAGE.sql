create or replace temporary view staging_countrytemp as    
select
	CountrySrcId as CountryTempId,
    CountryName
FROM dedup_countrytemp