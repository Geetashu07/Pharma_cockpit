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
      Rexcode AS ExternalIRReasonCode,
      ReasonDesc AS ExternalIRReasonDesc,
      VisitKey,
      VisitCycleCode,
      TimeIn,
      TimeOut,
      TXT1 AS ExternalIRTrack,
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
    TXT3 AS Brand,
    TXT4 AS Segment,
    TXT5 AS HierarchyType,
    TXT6 AS InStockQuantity,
    Decimal1 AS FacingQuantity,
    Decimal2 AS FacingCount,
    Decimal3 AS CategoryFacingCount,
    Decimal4 AS ProductExternalIRTrack,
    -- IsMSL,
    ROW_NUMBER() OVER(PARTITION BY CompanyCode, TxnKey, PrdCode, LocCode ORDER BY date_id_calc DESC, date_id_time DESC) AS ROWNUM,
    '$source' AS Source,
    source_filename AS SourceFile,
    date_id_calc AS date_id
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB02_MERCHDTL_DC)) AS src
WHERE ROWNUM = 1;