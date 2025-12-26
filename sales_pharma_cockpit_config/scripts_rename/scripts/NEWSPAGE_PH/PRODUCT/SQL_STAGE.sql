CREATE OR REPLACE TEMPORARY VIEW newspage_hc_product_stage AS 
  SELECT  
    CONCAT('Newspage_PH_', COALESCE(CountryCode_with_region, CountryCode_wo_region, CompanyCode), '_', ProductCode) AS ExecProductId,
    ProductCode as ExecProductSrcId,
    NULL AS ParentId,
    NULL AS ProductId,
    NULL AS ManualMapId,
    NULL AS IntelligentMapId,
    NULL AS IntelligentMapLastUpd,
    COALESCE(CountryCode_with_region, CountryCode_wo_region, CompanyCode) AS Country,
    'Newspage_PH' AS Source,
    SOURCEFILE AS SourceFile,
    FALSE AS IsDeleted,
    current_timestamp() AS CreatedDate,
    current_timestamp() AS LastModifiedDate,
    current_timestamp() AS ETLDate,    
    NationalCd AS ExternalId1,    
    NULL AS ExternalId2,
    NULL AS ExternalId3,
    NULL AS ExternalId4,    
    CASE
      WHEN ProductTypeCode = 'C' THEN 1
      ELSE 0
     END AS ExternalId5,    
    NULL AS OnekeyId,
    COALESCE(ProductDesc, ProductCode) || ' (' || ProductCode || ')' AS ProductDisplayName,
    ProductDesc AS ProductDesc,
    ProductCode AS ProductRBCode,
    EANUPCCode AS EANCode,    
    CatGroup AS ProductTypeCode_LOV,    
    cast(NULL AS string) AS ProductTypeCode,
    NULL AS ProductTypeDesc,
    UOMCode AS UnitOfMeasure,
    ProductStatus AS ProductStatus_LOV,
    CAST(NULL AS STRING) AS ProductStatus,
    BrandHierLevel3Code AS ProductGroup,
    -- BrandHierLevel8Code AS ProductGroup, -- in the future to map
    -- BrandHierLevel3Desc AS ProductGroupDescription, -- to extend table in the future by ProductGroupDescription
    NULL AS Brand,
    BrandHierLevel1Desc AS Brand_LOV,
    -- BrandHierLevel4Desc AS Brand_LOV, -- in the future to map
    NULL AS SubBrand,
    ProductDesc AS SubBrand_LOV,
    HandHeldDesc,
    NULL AS Sector,
    NULL AS CategoryGroup,
    NULL AS Category,
    NULL AS SubCategory,
    NULL AS SegmentGroup,
    NULL AS SegmentSubGroup,
    BrandHierlevel2Desc AS Segment,
    -- BrandHierlevel7Desc AS Segment, -- in the future to map
    NULL AS ConversionCases,
    NULL AS ConversionEaches
FROM (
  SELECT * 
  FROM newspage_ph_product_deduplicate AS dedup
    LEFT JOIN (
  SELECT 
    ManagementEntity, 
    CountryCode as CountryCode_with_region,
    region_id as region_id_country
    FROM $environment.country
  WHERE region_id IS NOT null) country_region ON dedup.CompanyCode = country_region.region_id_country    
    LEFT JOIN (
  SELECT 
    ManagementEntity, 
    CountryCode as CountryCode_wo_region
    FROM $environment.country
  WHERE ManagementEntity is not null and region_id is null) country ON dedup.CompanyCode = country.ManagementEntity AND country_region.region_id_country IS NULL) main
WHERE rownum = 1 AND COALESCE(CountryCode_with_region,CountryCode_wo_region, CompanyCode) IN $countries;