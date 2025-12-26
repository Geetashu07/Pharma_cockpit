CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_VISITPLAN AS
SELECT * FROM (
  SELECT 
    CompanyCode, 
    '$source' AS Source,
    VisitCycleCode,
    VisitCycleDesc,
    VisitCycleType,
    VisitDate,
    CustomerCode,
    PartnerCode,
    trim(SalesRepCode) AS SalesRepCode,
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (PartnerCode, trim(SalesRepCode), CustomerCode, VisitDate, VisitCycleCode, VisitCycleDesc, VisitCycleType) ORDER BY date_id_calc DESC) AS rownum
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB01_VISITPLAN)) AS src
WHERE ROWNUM = 1;