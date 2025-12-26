CREATE OR REPLACE TEMPORARY VIEW newspage_PH_BOM AS
SELECT PrdCd AS ProductCode
       , ChildPrdCd AS ChildProductCode
       , Qty AS Quantity
       , AllocPerc
       , (select countrycode from $environment.sales_pharma_cockpit_gold.mart_country where countrycode in $countries) as country
       , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
       , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
       , Source_Filename
       , current_timestamp() as etldate
       , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) as LastModifiedDate
       , 'Newspage_PH' as Source
FROM LAND_RB01_BOM;


CREATE OR REPLACE temporary view newspage_PH_BOM_DEDUP AS
SELECT * FROM (
  SELECT
  CONCAT(Source,'_', country, '_', ProductCode, '_', ChildProductCode ) as BomId,
  *,
  ROW_NUMBER() OVER (PARTITION BY (ProductCode, ChildProductCode) ORDER BY date_id DESC, date_id_time DESC) as ROWNUM
  FROM newspage_PH_BOM
)
WHERE ROWNUM = 1;