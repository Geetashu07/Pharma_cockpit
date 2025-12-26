CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_CUSTOMER AS
SELECT * FROM (
  SELECT
    CompanyCode,
    '$source' As Source,
    CustomerCode,
    CustomerDesc,
    CustomerStatus,
    'true' As IsActive,
    Source_Filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (CompanyCode, CustomerCode) ORDER BY date_id_calc DESC, CustomerCode) as ROWNUM
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB01_CUSTOMER)) AS src
WHERE ROWNUM = 1