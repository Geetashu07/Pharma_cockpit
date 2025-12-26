CREATE OR REPLACE TEMPORARY VIEW newspage_ph_product_raw AS
SELECT 
  CompanyCode,
  ProductCode, 
  ProductDesc,
  HandHeldDesc,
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
  MinNetRev, 
  NationalCd, 
  PackSize, 
  CatGroup, 
  MatGrade,
  Source_Filename AS SourceFile,
  SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
  RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
FROM LAND_RB01_PRODUCT;


CREATE OR REPLACE temporary view newspage_ph_product_deduplicate AS
SELECT * FROM (
  SELECT
  *,
  ROW_NUMBER() OVER (PARTITION BY (CompanyCode, ProductCode) ORDER BY date_id DESC, date_id_time DESC) as ROWNUM
  FROM newspage_ph_product_raw
)
WHERE ROWNUM = 1;