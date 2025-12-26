create or replace temporary view staging_country as    
select
    a.HashKey ,
    a.Continent, 
    a.CountryCode,
    a.Country,
    a.CountryCode3,
    a.UTCoffset,
    a.AltCountry,
    COALESCE(a.Region, b.region) AS Region,
    COALESCE(a.SubRegion,b.gtc_region,a.Region) as SubRegion
    --b.region as Supernova_Region,
    --b.gtc_region as Supernova_SubRegion
FROM dedup_country a  
right join (Select distinct(countrycode) from $environment.sales_pharma_cockpit_gold.mart_Country ) c on a.CountryCode = c.countrycode
left join   (Select distinct(mkt_tag),region,gtc_region from supernova$environment.sales_pharma_cockpit_gold.mart_target_d_country_map  where mkt_tag != "DONOTMAP") b on  a.CountryCode = b.mkt_tag 
