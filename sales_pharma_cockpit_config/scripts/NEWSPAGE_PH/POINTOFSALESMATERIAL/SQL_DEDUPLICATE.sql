CREATE OR REPLACE TEMPORARY VIEW dedup_pointofsalesmaterial_header AS
(
  SELECT
    CompanyCode,
    PartnerCode,
    PartnerName,
    SalesRepCode,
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
    Source_Filename
  FROM
    (
      SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY CompanyCode, TxnKey
            ORDER BY 
              substring(Source_Filename, instr(Source_Filename, 'date_id=')+8, 8) DESC,  -- date_id
              RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC -- date_id_time
          ) as rn
      FROM
        LAND_RB02_MERCHHDR_POSM
    )
  WHERE
    rn = 1
);

CREATE OR REPLACE TEMPORARY VIEW dedup_pointofsalesmaterial_details AS
(
  SELECT
    CompanyCode,
    TxnKey,
    POSMCode,
    POSMDesc,
    BrandCode,
    BrandDesc,
    SegmentCode,
    SegmentDesc,
    LocCode,
    LocName,
    AmtSited,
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
    Source_Filename
  FROM
    (
      SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY CompanyCode, TxnKey, POSMCode, BrandCode, SegmentCode
            ORDER BY substring(Source_Filename, instr(Source_Filename, 'date_id=')+8, 8) DESC, -- date_id
            RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC -- date_id_time
          ) as rn
      FROM
        LAND_RB02_MERCHDTL_POSM
    )
  WHERE
    rn = 1
);

CREATE OR REPLACE TEMPORARY VIEW dedup_pointofsalesmaterial AS
(
  SELECT
    *
  FROM
    (
      SELECT
        d.CompanyCode,
        h.VisitKey,
        h.POSCode,
        d.POSMCode,
        d.POSMDesc,
        d.BrandCode,
        d.BrandDesc,
        h.SalesRepCode,
        h.NodeID,
        d.SegmentCode,
        d.SegmentDesc,
        d.LocCode,
        d.LocName,
        h.TrxDate,
        h.TimeIn,
        h.TimeOut,
        d.AmtSited,
        h.VisitCycleCode,
        'Newspage_PH' AS Source,
        d.Source_Filename,
        ROW_NUMBER() OVER (
            PARTITION BY d.CompanyCode, h.VisitKey, d.POSMCode, d.BrandCode, d.SegmentCode
            ORDER BY substring(d.Source_Filename, instr(d.Source_Filename, 'date_id=')+8, 8) DESC, h.TrxTimestamp DESC
          ) as rn
      FROM
        dedup_pointofsalesmaterial_details d
          INNER JOIN dedup_pointofsalesmaterial_header h
            ON d.TxnKey = h.TxnKey
            AND d.CompanyCode = h.CompanyCode
    )
  WHERE
    rn = 1
);