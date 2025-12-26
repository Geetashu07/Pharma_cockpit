CREATE OR REPLACE TEMPORARY VIEW DEDUP_DIM_ACCOUNT_TERRITORY_2 AS
SELECT 
  CompanyCode,
  '$source' AS Source,
  TreeId,
  NodeId,
  LevelNo,
  PnodeId,
  NodeDesc,
  SalesOfficeCd,
  CreateDate,
  POSCode,
  SourceFile,
  date_id
FROM(
  SELECT 
    CompanyCode,
    TreeId,
    NodeId,
    LevelNo,
    PnodeId,
    NodeDesc,
    SalesOfficeCd,
    CreateDate,
    POSCode,
    source_filename as SourceFile,
    date_id_calc AS date_id,
    row_number() OVER (PARTITION BY (POSCode,CompanyCode,NodeId,date_id_calc)  ORDER BY (date_id_calc) DESC) as ROWNUM
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB02_GEOTREE)
  WHERE POSCode IS NOT NULL
  )
WHERE ROWNUM = 1;