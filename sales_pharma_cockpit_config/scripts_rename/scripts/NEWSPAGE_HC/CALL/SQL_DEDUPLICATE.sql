CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_VISITEXEC AS
SELECT * FROM (
  SELECT
    CompanyCode,
    '$source' AS Source,
    VisitKey,
    VisitDate, 
    CustomerCode,
    SalesRepCode, 
    VisitStatus,
    TimeIn,
    TimeOut,
    TimeInLatitude, 
    TimeInLongitude,    
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (VisitKey) ORDER BY date_id_calc DESC) AS rownum
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB01_VISITEXEC)) AS src
WHERE ROWNUM = 1;


CREATE OR REPLACE TEMPORARY VIEW dedup_RB02_GEOTREE AS
SELECT * FROM (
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
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (PosCode, NodeId) ORDER BY date_id_calc DESC) AS rownum
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB02_GEOTREE)) AS src
WHERE ROWNUM = 1;