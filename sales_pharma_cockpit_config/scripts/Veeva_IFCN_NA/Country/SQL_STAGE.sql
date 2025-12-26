create or replace temporary view staging_country as    
select
    concat("Veeva_IFCN_NA_",CountryCode,'_',CountrySrcId) AS CountryId,
    CountrySrcId,
    CountryName,
    CountryCurrency,
    cast("Veeva_IFCN_NA" as STRING) AS Source,
    cast(0 as BOOLEAN) AS IsDeleted,
    CreatedDate,
    LastModifiedDate,
    current_timestamp() AS ETLDate,
    CurrencyCode,
    ManagementEntity,
    ManagementEntityCode,
	LegalEntityGroup,
    BusinessAreaCode,
    BusinessAreaName,
    BusinessRegionCode,
    BusinessRegionName,
    GeographicalRegionCode,
    GeographicalRegionName,
    CountryCode,
    SystemModstamp,
    SourceFile,
    cast(null as STRING) as CockpitCode,
    cast(null as STRING) as MRACode
FROM dedup_country
where CountryCode in $countries