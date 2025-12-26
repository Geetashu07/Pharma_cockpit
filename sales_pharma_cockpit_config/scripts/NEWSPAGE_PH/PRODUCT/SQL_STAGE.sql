CREATE
OR REPLACE TEMPORARY VIEW newspage_hc_product_stage AS
SELECT
  CONCAT(
    'Newspage_PH_',
    COALESCE(
      CountryCode_with_region,
      CountryCode_wo_region,
      m.CompanyCode
    ),
    '_',
    m.ProductCode
  ) AS ExecProductId,
  m.ProductCode AS ExecProductSrcId,
  NULL AS ParentId,
  NULL AS ProductId,
  NULL AS ManualMapId,
  NULL AS IntelligentMapId,
  NULL AS IntelligentMapLastUpd,
  COALESCE(
    CountryCode_with_region,
    CountryCode_wo_region,
    m.CompanyCode
  ) AS Country,
  'Newspage_PH' AS Source,
  m.SOURCEFILE AS SourceFile,
  FALSE AS IsDeleted,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS LastModifiedDate,
  current_timestamp() AS ETLDate,
  m.NationalCd AS ExternalId1,
  NULL AS ExternalId2,
  NULL AS ExternalId3,
  NULL AS ExternalId4,
  CASE
    WHEN m.ProductTypeCode = 'C' THEN 1
    ELSE 0
  END AS ExternalId5,
  NULL AS OnekeyId,
  COALESCE(m.ProductDesc, m.ProductCode) || ' (' || m.ProductCode || ')' AS ProductDisplayName,
  m.ProductDesc AS ProductDesc,
  m.ProductCode AS ProductRBCode,
  m.EANUPCCode AS EANCode,
  m.CatGroup AS ProductTypeCode_LOV,
  CAST(NULL AS STRING) AS ProductTypeCode,
  NULL AS ProductTypeDesc,
  m.UOMCode AS UnitOfMeasure,
  m.ProductStatus AS ProductStatus_LOV,
  CAST(NULL AS STRING) AS ProductStatus,
  m.BrandHierLevel3Code AS ProductGroup,
  array_join(
    array_distinct(
      split(
        trim(
          ','
          FROM
            m.BrandHierLevel1Code
        ),
        ','
      )
    ),
    ','
  ) AS BrandCode,
  NULL AS Brand,
  m.BrandHierLevel1Desc AS Brand_LOV,
  NULL AS SubBrand,
  m.ProductDesc AS SubBrand_LOV,
  m.HandHeldDesc,
  NULL AS Sector,
  NULL AS CategoryGroup,
  NULL AS Category,
  NULL AS SubCategory,
  NULL AS SegmentGroup,
  NULL AS SegmentSubGroup,
  array_join(
    array_distinct(
      split(
        trim(
          ','
          FROM
            m.BrandHierLevel2Code
        ),
        ','
      )
    ),
    ','
  ) AS SegmentCode,
  m.BrandHierlevel2Desc AS Segment,
  NULL AS ConversionCases,
  NULL AS ConversionEaches,
  m.ParentProductCode,
  COALESCE(
    p.ProductDesc || ' (' || p.ProductCode || ')',
    NULL
  ) AS ParentProductDescription
FROM
  (
    SELECT
      *
    FROM
      newspage_ph_product_deduplicate AS dedup
      LEFT JOIN (
        SELECT
          ManagementEntity,
          CountryCode AS CountryCode_with_region,
          region_id AS region_id_country
        FROM
          $environment.sales_pharma_cockpit_gold.mart_country
        WHERE
          region_id IS NOT NULL
      ) country_region ON dedup.CompanyCode = country_region.region_id_country
      LEFT JOIN (
        SELECT
          ManagementEntity,
          CountryCode AS CountryCode_wo_region
        FROM
          $environment.sales_pharma_cockpit_gold.mart_country
        WHERE
          ManagementEntity IS NOT NULL
          AND region_id IS NULL
      ) country ON dedup.CompanyCode = country.ManagementEntity
      AND country_region.region_id_country IS NULL
  ) m
  LEFT JOIN newspage_ph_product_deduplicate p ON m.ParentProductCode = p.ProductCode
WHERE
  m.rownum = 1
  AND COALESCE(
    CountryCode_with_region,
    CountryCode_wo_region,
    m.CompanyCode
  ) IN $countries;