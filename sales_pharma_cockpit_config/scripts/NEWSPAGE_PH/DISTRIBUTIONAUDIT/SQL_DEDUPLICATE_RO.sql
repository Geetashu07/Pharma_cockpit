CREATE OR REPLACE TEMPORARY VIEW newspage_ph_shelfcheck_detail_dedup AS
SELECT *
FROM (
  SELECT
    CompanyCode,
    TxnKey,
    SegmentCode,
    SegmentDesc,
    TargetShelfLevel,
    ActualShelfLabel,
    ActualSOS,
    ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey, SegmentDesc ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
    '$source' AS Source,
    source_filename AS SourceFile,
    date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHDTL_SHELFCHECK)) AS src
WHERE ROWNUM = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_unique_audits AS
SELECT *
FROM (
  SELECT
    hd.CompanyCode,
    hd.PartnerCode,
    hd.PartnerName,
    hd.SalesRepCode,
    hd.SalesRepName,
    hd.POSCode,
    hd.POSName,
    hd.TxnKey,
    hd.TrxNo,
    hd.TrxStatus,
    DATE(hd.TrxDate) AS TrxDate,
    hd.TrxTimestamp,
    hd.ExternalIRReasonCode,
    hd.ExternalIRReasonDesc,
    hd.ExternalIRTrack,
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
    -- dt.TXT3,
    -- dt.TXT4,
    -- dt.TXT5,
    -- dt.TXT6,
    -- dt.Decimal1,
    -- dt.Decimal2,
    -- dt.Decimal3,    
    dt.Brand,
    dt.Segment,
    dt.HierarchyType,
    dt.InStockQuantity,
    dt.FacingQuantity,
    dt.FacingCount,
    dt.CategoryFacingCount,
    dt.ProductExternalIRTrack,
    dt.InVisibility,
    dt.InSales,
    dt.IsMSL,
    dt.MSLType,
    sdt.TargetShelfLevel,
    sdt.ActualShelfLabel,
    sdt.ActualSOS,
    ROW_NUMBER() OVER(PARTITION BY hd.CompanyCode, hd.POSCode, hd.SalesRepCode, DATE(hd.TrxDate), dt.PrdCode, dt.LocCode ORDER BY hd.TrxTimestamp DESC) AS ROWNUM
  FROM newspage_ph_distributionaudit_header_dedup hd
  INNER JOIN newspage_ph_distributionaudit_detail_dedup dt on hd.TxnKey = dt.TxnKey AND hd.CompanyCode = dt.CompanyCode
  LEFT JOIN newspage_ph_shelfcheck_detail_dedup sdt on hd.TxnKey = sdt.TxnKey AND hd.CompanyCode = sdt.CompanyCode AND dt.Segment = sdt.SegmentDesc
  )
WHERE ROWNUM = 1