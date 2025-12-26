CREATE OR REPLACE TEMPORARY VIEW newspage_hc_product_stage AS 
  SELECT  
    CONCAT('Newspage_HC_', COALESCE(CountryCode_with_region, CountryCode_wo_region, CompanyCode), '_', ProductCode) AS ExecProductId,
    ProductCode as ExecProductSrcId,
    NULL AS ParentId,
    NULL AS ProductId,
    NULL AS ManualMapId,
    NULL AS IntelligentMapId,
    NULL AS IntelligentMapLastUpd,
    COALESCE(CountryCode_with_region, CountryCode_wo_region, CompanyCode) AS Country,
    'Newspage_HC' AS Source,
    SOURCEFILE AS SourceFile,
    FALSE AS IsDeleted,
    current_timestamp() AS CreatedDate,
    current_timestamp() AS LastModifiedDate,
    current_timestamp() AS ETLDate,
    NULL AS ExternalId1,--previously: region_id from extraction file
    NULL AS ExternalId2,
    NULL AS ExternalId3,
    NULL AS ExternalId4,
    NULL AS ExternalId5,
    NULL AS OnekeyId,
    COALESCE(ProductDesc, ProductCode) AS ProductDisplayName,
    COALESCE(ProductDesc, ProductCode) AS ProductDesc,
    NULL AS ProductRBCode, --PRODUCT_SKU AS ProductRBCode,
    NULL AS EANCode, --EAN_CODE AS EANCode,
    NULL AS ProductTypeCode_LOV, --PRODUCT_TYPE AS ProductTypeCode_LOV,
    cast(NULL AS string) AS ProductTypeCode,
    NULL AS ProductTypeDesc,
    NULL AS UnitOfMeasure,
    ProductStatus AS ProductStatus_LOV, --previously: ACTV/INC
    CAST(NULL AS STRING) AS ProductStatus,
    NULL AS ProductGroup,
    NULL AS Brand,
    BrandHierLevel4Desc AS Brand_LOV,
    NULL AS SubBrand,
    ProductDesc AS SubBrand_LOV,
    NULL AS Sector,
    NULL AS CategoryGroup,
    NULL AS Category,
    NULL AS SubCategory,
    NULL AS SegmentGroup,
    NULL AS SegmentSubGroup,
    NULL AS Segment,
    NULL AS ConversionCases,
    NULL AS ConversionEaches
FROM (
  SELECT * FROM newspage_hc_product_deduplicate AS dedup
    LEFT JOIN (
      SELECT 
        ManagementEntity, 
        CountryCode as CountryCode_with_region,
        region_id as region_id_country
      FROM $environment.country
      WHERE region_id IS NOT null 
    ) country_region
    ON dedup.CompanyCode = country_region.region_id_country    
    LEFT JOIN (
      SELECT 
        ManagementEntity, 
        CountryCode as CountryCode_wo_region
      FROM $environment.country
      WHERE ManagementEntity is not null and region_id is null
    ) country
    ON dedup.CompanyCode = country.ManagementEntity
    AND country_region.region_id_country IS NULL
  ) main
  WHERE rownum = 1
  AND COALESCE(CountryCode_with_region,CountryCode_wo_region, CompanyCode) IN $countries;