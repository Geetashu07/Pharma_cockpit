CREATE OR REPLACE TEMPORARY VIEW newspage_ph_pb_header AS
SELECT
  *
FROM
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
      PlayBkCat,
      Txt1 AS PowerDetailing,
      Txt2 AS NoAttendees,
      Txt3,
      Txt4 AS AttendeeType,
      Txt5 AS AttendeePresence,
      Txt6 AS DetailingType,
      COALESCE(Decimal1, '1') AS Decimal1,
      COALESCE(Decimal2, '') AS Decimal2,
      Decimal3,
      Decimal4,
      ROW_NUMBER() OVER (
          PARTITION BY CompanyCode, TxnKey, Decimal2, Decimal1
          ORDER BY date_id_calc DESC, date_id_time DESC
        ) AS ROWNUM,
      '$source' AS Source,
      source_filename AS SourceFile,
      date_id_calc AS date_id
    FROM
      (
        SELECT
          *,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time
        FROM
          LAND_RB02_MERCHHDR_PB
      )
  ) AS src
WHERE
  ROWNUM = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_pb_details AS
SELECT
  *
FROM
  (
    SELECT
      CompanyCode,
      TxnKey,
      TxnCode,
      TxnDesc,
      Value,
      TimeIn,
      TimeOut,
      Txt1 AS ContentType,
      Txt2 AS ContentDesc,
      Txt3 AS ContentId,
      Txt4 AS KeyMessage,
      Txt5 AS Response1,
      Txt6 AS Response2,
      Decimal1 AS Response3,
      Decimal2 AS Response4,
      Decimal3 AS Response5,
      Decimal4 AS Response6,
      -- ContentId,
      -- ContentDescription,
      Brand,
      PageReaction,
      PageReactionRemark,
      PageDuration,
      CAST(IF(PageNumber = 'M', '0', COALESCE(PageNumber, '1')) AS TINYINT) as PageNumber,
      ROW_NUMBER() OVER (
          PARTITION BY
            CompanyCode,
            TxnKey,
            TxnCode,
            Txt3,
            CAST(IF(PageNumber = 'M', '0', COALESCE(PageNumber, '1')) AS TINYINT)
          ORDER BY date_id_calc DESC, date_id_time DESC
        ) AS ROWNUM,
      '$source' AS Source,
      source_filename AS SourceFile,
      date_id_calc AS date_id
    FROM
      (
        SELECT
          *,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time
        FROM
          LAND_RB02_MERCHDTL_PB
      )
  ) AS src
WHERE
  ROWNUM = 1;