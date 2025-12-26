CREATE OR REPLACE TEMPORARY VIEW newspage_hc_product_raw AS
SELECT 
  CompanyCode, 
  ProductCode, 
  ProductDesc, 
  ProductTypeCode, 
  ProductTypeDesc, 
  ProductGroup, 
  BrandHierLevel1Code, 
  BrandHierLevel1Desc, 
  BrandHierLevel2Code, 
  BrandHierLevel2Desc, 
  BrandHierLevel3Code, 
  BrandHierLevel3Desc, 
  BrandHierLevel4Code, 
  BrandHierLevel4Desc, 
  BrandHierLevel5Code, 
  BrandHierLevel5Desc, 
  BrandHierLevel6Code, 
  BrandHierLevel6Desc, 
  BrandHierLevel7Code, 
  BrandHierLevel7Desc, 
  BrandHierLevel8Code, 
  BrandHierLevel8Desc, 
  BrandHierLevel9Code, 
  BrandHierLevel9Desc, 
  UomCode, 
  ProductStatus, 
  UomLevel, 
  GrossWeightQty, 
  WeightUnitQty, 
  NetWeightQty, 
  EANUPCCode,
  source_filename AS SourceFile,
  SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
FROM LAND_RB01_Product
WHERE ProductCode != 'ProductCode';


CREATE OR REPLACE temporary view newspage_hc_product_deduplicate AS
SELECT * FROM (
  SELECT
  *,
  ROW_NUMBER() OVER (PARTITION BY (ProductCode) ORDER BY date_id DESC) as ROWNUM
  FROM newspage_hc_product_raw
)
WHERE ROWNUM = 1;