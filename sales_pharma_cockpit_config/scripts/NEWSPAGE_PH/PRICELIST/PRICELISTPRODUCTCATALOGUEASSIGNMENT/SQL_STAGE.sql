CREATE OR REPLACE TEMPORARY VIEW STAGE_PRICELISTPRODUCTCATALOGUEASSIGNMENT AS
(
  SELECT
    concat_ws('_', 'Newspage_PH', CompanyCode, PriceListCode) AS PriceListId,
    PriceListCode AS PriceListSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, ProductCatalogueCode) AS ProductCatalogueId,
    ProductCatalogueCode AS ProductCatalogueSrcId,
    CompanyCode AS Country,
    'Newspage_PH' AS Source,
    Source_Filename AS SourceFile,
    current_timestamp() AS LastModifiedDate,
    current_timestamp() AS ETLDate,
    current_timestamp() AS CreatedDate
  FROM
    DEDUP_PRCLIST_PRDCATA_ASSIGNMENT
);