CREATE OR REPLACE TEMPORARY VIEW newspage_ph_fa_header_dedup AS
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
        Txt1,
        Txt2,
        Txt3,
        Txt4,
        Txt5,
        Txt6,
        Decimal1,
        Decimal2,
        Decimal3,
        Decimal4,
        ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
        '$source' AS Source,
        source_filename AS SourceFile,
        date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHHDR_FA)) AS src
WHERE ROWNUM = 1;


CREATE OR REPLACE TEMPORARY VIEW newspage_ph_fa_detail_dedup AS
SELECT *
FROM (
    SELECT 
        CompanyCode,
        TxnKey,
        TxnCode,
        TxnDesc,
        Brand,
        Value,
        LocCode,
        LocName,
        Txt1,
        Txt2,
        Txt3,
        Txt4,
        Txt5 AS IsCompetitor,
        Txt6,
        Decimal1 AS FacingValueByCategory,
        Decimal2 AS TotalSizeOfShelf,
        Decimal3,
        Decimal4,
        -- IsCompetitor,
        -- FacingValueByCategory,
        -- TotalSizeOfShelf,
        ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey, TxnCode ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
        '$source' AS Source,
        source_filename AS SourceFile,
        date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHDTL_FA)) AS src
WHERE ROWNUM = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_fa_unique_audits AS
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
    dt.Source,
    dt.SourceFile,
    dt.Date_id,    
    dt.TxnCode,
    dt.TxnDesc,
    dt.Brand,
    dt.Value,
    dt.LocCode,
    dt.LocName,
    dt.IsCompetitor,
    dt.FacingValueByCategory,
    dt.TotalSizeOfShelf,    
    ROW_NUMBER() OVER(PARTITION BY hd.CompanyCode, hd.TxnKey, dt.TxnCode ORDER BY hd.TrxTimestamp DESC) AS ROWNUM
  FROM newspage_ph_fa_header_dedup hd
  INNER JOIN newspage_ph_fa_detail_dedup dt ON hd.TxnKey = dt.TxnKey AND hd.CompanyCode = dt.CompanyCode)
WHERE ROWNUM = 1;