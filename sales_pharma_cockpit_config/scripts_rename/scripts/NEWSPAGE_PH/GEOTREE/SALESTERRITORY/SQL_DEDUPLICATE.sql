CREATE OR REPLACE TEMP VIEW dedup_GEOTREE AS
SELECT *
FROM(
  SELECT 
    CompanyCode,
    TreeID,
    NodeID,
    LevelNo,
    PNodeID,
    NodeDesc,
    CreateDate,
    EndDate,
    VirtualFlag,
    '$source' AS Source,
    'false' As IsDeleted,
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (CompanyCode, TreeID, NodeID, LevelNo, PNodeID, NodeDesc, CreateDate, EndDate, VirtualFlag) ORDER BY date_id_calc DESC, date_id_time DESC) as ROWNUM
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB01_GEOTREE)) AS src
WHERE ROWNUM = 1;