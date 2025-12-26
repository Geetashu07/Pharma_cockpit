CREATE OR REPLACE TEMP VIEW dedup_PARTNERPOS_TERRITORY_MASTER AS
SELECT *
FROM(
  SELECT 
    CompanyCode,
    PartnerCode,
    POSCode,
    TreeId,
    NodeId,
    LevelNo,
    StartDate,
    EndDate,
    Txt1,
    Txt2,
    Txt3,
    Txt4,
    Txt5,
    Decimal1,
    Decimal2,
    Decimal3,
    Decimal4,
    Decimal5,
    '$source' AS Source,
    'false' As IsDeleted,
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (CompanyCode, PartnerCode, POSCode, TreeID, NodeID, LevelNo, StartDate, EndDate) ORDER BY date_id_calc DESC, date_id_time DESC) as ROWNUM
FROM (
SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time 
FROM LAND_RB01_PARTNERPOS_TRTY)) AS src
WHERE ROWNUM = 1;