CREATE OR REPLACE TEMPORARY VIEW universal_BOM AS
SELECT Parent_Prod_Num AS ProductCode
       , Child_Prod_Num AS ChildProductCode
       , Quantity
       , Ratio_Factor AS AllocPerc
       , Country
       , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
       , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
       , Source_Filename
       , current_timestamp() as etldate
       , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) as LastModifiedDate
       , 'Universal' as Source
FROM LAND_BOM;


CREATE OR REPLACE temporary view Universal_BOM_DEDUP AS
SELECT * FROM (
  SELECT
  CONCAT(Source,'_', country, '_', ProductCode, '_', ChildProductCode ) as BomId,
  *,
  ROW_NUMBER() OVER (PARTITION BY (ProductCode, ChildProductCode) ORDER BY date_id DESC, date_id_time DESC) as ROWNUM
  FROM universal_BOM
)
WHERE ROWNUM = 1;