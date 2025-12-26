CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_header_dedup AS
SELECT *
FROM (
  SELECT
      CompanyCode,
      PartnerCode,
      PartnerName,
      UPPER(SalesRepCode) AS SalesRepCode,
      SalesRepName,
      POSCode,
      POSName,
      UserID,
      TreeID,
      NodeID,
      TxnKey,
      TrxNo,
      TrxStatus,
      TrxDate,
      TrxTimestamp,
      Rexcode,
      VisitKey,
      VisitCycleCode,
      TimeIn,
      TimeOut,
      TXT1,
      TXT2,
      TXT3,
      TXT4,
      TXT5,
      TXT6,
      Decimal1,
      Decimal2,
      Decimal3,
      Decimal4,
      ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
      '$source' AS Source,
      source_filename AS SourceFile,
      date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHHDR_DC)) AS src
WHERE ROWNUM = 1;


CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_detail_dedup AS
SELECT *
FROM (
  SELECT 
    CompanyCode,
    TxnKey,
    TxnCode,
    TxnDesc,
    Value,
    LocCode,
    LocName,
    PrdType,
    PrdCode,
    DistStatus,
    RsnCd,
    InVisibility,
    InSales,
    TXT1 AS IsMSL,
    TXT2 AS MSLType,
    TXT3,
    TXT4,
    TXT5,
    TXT6,
    Decimal1,
    Decimal2,
    Decimal3,
    Decimal4,
    -- IsMSL,
    ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey, PrdCode, LocCode ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
    '$source' AS Source,
    source_filename AS SourceFile,
    date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHDTL_DC)) AS src
WHERE ROWNUM = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_unique_audits AS
SELECT *
FROM (
  SELECT
    hd.CompanyCode,
    hd.PartnerCode,
    hd.PartnerName,
    UPPER(hd.SalesRepCode) AS SalesRepCode,
    hd.SalesRepName,
    hd.POSCode,
    hd.POSName,
    hd.TxnKey,
    hd.TrxNo,
    hd.TrxStatus,
    hd.TrxDate,
    hd.TrxTimestamp,
    hd.VisitKey,
    hd.VisitCycleCode,
    hd.TimeIn,
    hd.TimeOut,
    hd.Source,
    dt.Date_id,
    dt.SourceFile,
    dt.Value,
    dt.LocCode,
    dt.LocName,
    dt.PrdType,
    dt.PrdCode,
    dt.DistStatus,
    dt.RsnCd,
    -- dt.TXT1,
    -- dt.TXT2,
    dt.TXT3,
    dt.TXT4,
    dt.TXT5,
    dt.TXT6,
    dt.Decimal1,
    dt.Decimal2,
    dt.Decimal3,
    dt.Decimal4,
    dt.InVisibility,
    dt.InSales,
    dt.IsMSL,
    dt.MSLType,
    ROW_NUMBER() OVER(PARTITION BY hd.CompanyCode, hd.VisitKey, dt.PrdCode, dt.LocCode ORDER BY hd.TrxTimestamp DESC) AS ROWNUM
  FROM newspage_ph_distributionaudit_header_dedup hd
  INNER JOIN newspage_ph_distributionaudit_detail_dedup dt on hd.TxnKey = dt.TxnKey AND hd.CompanyCode = dt.CompanyCode)
WHERE ROWNUM = 1