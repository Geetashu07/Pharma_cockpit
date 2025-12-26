CREATE OR REPLACE TEMPORARY VIEW DEDUP_DIM_ACCOUNT_2 AS
SELECT 
  CompanyCode,
  POSCode,
  POSStatus,
  POSDesc,
  BusinessName,
  Address,
  City,
  PostalCode,
  POSType,
  KeyAccRegGroup,
  Latitude,
  Longitude,
  POSCreationDate,
  SourceFile,
  date_id
FROM(
  SELECT 
    CompanyCode,
    POSCode,
    POSStatus,
    POSDesc,
    BusinessName,
    Address,
    City,
    PostalCode,
    POSType,
    KeyAccRegGroup,
    Latitude,
    Longitude,
    POSCreationDate,
    source_filename as SourceFile,
    date_id_calc AS date_id,
    row_number() OVER (PARTITION BY (POSCode,CompanyCode,date_id_calc)  ORDER BY (date_id_calc) DESC) as ROWNUM
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB01_PARTNERPOS)
  WHERE 
    POSCode is not null and POSCode <> '-'
  )
WHERE ROWNUM = 1