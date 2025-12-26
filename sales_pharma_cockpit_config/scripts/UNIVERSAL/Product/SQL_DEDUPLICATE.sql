CREATE OR REPLACE TEMPORARY VIEW DEDUP_PRODUCT AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
ExternalId1,
ExternalId2,
ExternalId3,
ExternalId4,
ExternalId5,
ProductDisplayName,
ProductRBCode,
EANCode,
UnitOfMeasure,
ProductStatus as ProductStatus_LOV,
ProductTypeCode as ProductTypeCode_LOV,
ProductTypeDesc,
ProductGroup,
Brand as Brand_LOV,
SubBrand as SubBrand_LOV,
Sector,
CategoryGroup,
Category,
SubCategory,
SegmentGroup,
SegmentSubGroup,
ConversionCases,
ConversionEaches,
Country,
Source_Filename AS SourceFile,
IsDeleted,
CreatedDate,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
'Universal' as Source,
current_timestamp() as ETLDate
FROM LAND_Product
)
WHERE rowNum =1;