CREATE OR REPLACE TEMPORARY VIEW dedup_newproductdevelopment_header AS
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
              substring(Source_Filename, instr(Source_Filename, 'date_id=')+8, 8) DESC, -- date_id
              RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC -- date_id_time
          ) as rn
      FROM
        LAND_RB02_MERCHHDR_NPD
    )
  WHERE
    rn = 1
);

CREATE OR REPLACE TEMPORARY VIEW dedup_newproductdevelopment_details AS
(
  SELECT
    CompanyCode,
    TxnKey,
    PrdCode,
    PrdDesc,
    IsSKUDetailed,
    IsSKUOrdered,
    IsSKUVisible,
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
            PARTITION BY CompanyCode, TxnKey, PrdCode
            ORDER BY 
              substring(Source_Filename, instr(Source_Filename, 'date_id=')+8, 8) DESC, -- date_id
              RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC -- date_id_time
          ) as rn
      FROM
        LAND_RB02_MERCHDTL_NPD
    )
  WHERE
    rn = 1
);

CREATE OR REPLACE TEMPORARY VIEW dedup_newproductdevelopment AS
(
  SELECT
    *
  FROM
    (
      SELECT
        d.CompanyCode,
        h.VisitKey,
        h.POSCode,
        d.PrdCode,
        h.SalesRepCode,
        h.NodeID,
        h.VisitCycleCode,
        h.TrxDate,
        d.IsSKUDetailed,
        d.IsSKUOrdered,
        d.IsSKUVisible,
        'Newspage_PH' AS Source,
        d.Source_Filename,
        ROW_NUMBER() OVER (
            PARTITION BY d.CompanyCode, h.VisitKey, d.PrdCode
            ORDER BY 
              substring(d.Source_Filename, instr(d.Source_Filename, 'date_id=')+8, 8) DESC, -- date_id
              h.TrxTimestamp DESC
          ) as rn
      FROM
        dedup_newproductdevelopment_details d
          INNER JOIN dedup_newproductdevelopment_header h
            ON d.TxnKey = h.TxnKey
            AND d.CompanyCode = h.CompanyCode
    )
  WHERE
    rn = 1
);