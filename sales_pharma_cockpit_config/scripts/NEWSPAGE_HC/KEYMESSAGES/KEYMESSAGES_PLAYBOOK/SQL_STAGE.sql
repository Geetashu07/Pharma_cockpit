CREATE OR REPLACE TEMPORARY VIEW newspage_hc_pb_staging AS
SELECT
  hdr.CompanyCode,
  hdr.PartnerCode,
  hdr.PartnerName,
  hdr.SalesRepCode,
  hdr.SalesRepName,
  hdr.POSCode,
  hdr.POSName,
  hdr.TxnKey,
  hdr.TrxNo,
  hdr.TrxStatus,
  hdr.TrxDate,
  hdr.TrxTimestamp,
  hdr.Rexcode,
  hdr.VisitKey,
  hdr.VisitCycleCode,
  hdr.TimeIn AS TimeInHdr,
  hdr.TimeOut AS TimeOutHdr,
  hdr.PlayBkCat,
  hdr.Source,
  hdr.CompanyCode AS CompanyCode2,
  hdr.PowerDetailing,
  hdr.DetailingType,
  hdr.AttendeeType,
  hdr.Decimal1,
  hdr.Decimal2,
  hdr.AttendeePresence,
  hdr.NoAttendees,
  dtl.Brand,
  dtl.TxnCode,
  dtl.TxnDesc,
  dtl.TimeIn AS TimeInDtl,
  dtl.TimeOut AS TimeOutDtl,
  dtl.ContentId,
  dtl.ContentDesc,
  dtl.ContentType,
  dtl.KeyMessage,
  -- dtl.ContentName,
  -- dtl.ContentType,
  dtl.PageReaction,
  dtl.PageReactionRemark,
  dtl.PageDuration,
  dtl.PageNumber,
  IF(TRIM(dtl.Response1) = "", NULL, dtl.Response1) AS Response1,
  IF(TRIM(dtl.Response2) = "", NULL, dtl.Response2) AS Response2,
  IF(TRIM(dtl.Response3) = "", NULL, dtl.Response3) AS Response3,
  IF(TRIM(dtl.Response4) = "", NULL, dtl.Response4) AS Response4,
  IF(TRIM(dtl.Response5) = "", NULL, dtl.Response5) AS Response5,
  IF(TRIM(dtl.Response6) = "", NULL, dtl.Response6) AS Response6,
  dtl.SourceFile,
  dtl.date_id
FROM
  newspage_hc_pb_header AS hdr
    INNER JOIN newspage_hc_pb_details AS dtl
      ON hdr.TxnKey = dtl.TxnKey
      AND hdr.CompanyCode = dtl.CompanyCode;

CREATE OR REPLACE TEMPORARY VIEW newspage_hc_pb_presentation_staging AS
SELECT
  *
FROM
  (
    SELECT
      CompanyCode,
      TxnCode,
      TxnDesc,
      Brand,
      SourceFile,
      date_id,
      Source,
      ROW_NUMBER() OVER (PARTITION BY CompanyCode, TxnCode ORDER BY date_id DESC) AS rownum
    FROM
      newspage_hc_pb_staging
  ) AS base
WHERE
  rownum = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_keymessages AS
SELECT
  *
FROM
  (
    SELECT
      CONCAT_WS('_', 'Newspage_HC', CompanyCode, TxnKey, Decimal2, Decimal1) AS KeyMessagesId,
      CONCAT_WS('_', TxnKey, Decimal2, Decimal1) AS KeyMessagesSrcId,
      FALSE AS IsDeleted,
      CONCAT_WS('_', 'Newspage_HC', CompanyCode, POSCode) AS ExecAccountId,
      POSCode AS ExecAccountSrcId,
      CONCAT_WS('_', Source, CompanyCode, VisitKey) AS CallId,
      VisitKey AS CallSrcId,
      NULL AS ExecProductGroupSrcId,
      NULL AS ExecProductGroupId,
      NULL AS ExecProductSrcId,
      NULL AS ExecProductId,
      CONCAT_WS('_', 'Newspage_HC', CompanyCode, TxnCode) AS PresentationId,
      CONCAT_WS('_', TxnCode) AS PresentationSrcId,
      NULL AS KeyMessageSrcId,
      NULL AS KeyMessageId,
      KeyMessage,
      -- CONCAT(DATE_FORMAT(TimeInHdr, 'y'), DATE_FORMAT(TimeInHdr, 'LL'), DATE_FORMAT(TimeInHdr, 'dd')) as CallDate,
      TimeInHdr AS CallDate,
      CURRENT_TIMESTAMP() AS CreatedDate,
      TO_TIMESTAMP(
        CAST(
          CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE
        )
      ) AS LastModifiedDate,
      NULL AS Reaction_LOV,
      Response1,
      Response2,
      Response3,
      Response4,
      Response5,
      Response6,
      PowerDetailing,
      DetailingType,
      AttendeeType,
      AttendeePresence,
      NoAttendees,
      ContentType,
      ContentDesc,
      ContentId,
      TxnKey,
      Rexcode,
      ARRAY_JOIN(ARRAY_DISTINCT(SPLIT(TRIM(',' FROM brand), ',')), ',') AS BrandCode,
      NULL AS Segment,
      NULL AS StartTime,
      NULL AS DisplayOrder,
      DATEDIFF(
        SECOND,
        TO_TIMESTAMP(TimeInDtl, 'yyyy-MM-dd HH:mm:ss'),
        TO_TIMESTAMP(TimeOutDtl, 'yyyy-MM-dd HH:mm:ss')
      ) AS Duration,
      'Newspage_HC' AS Source,
      SourceFile,
      CURRENT_TIMESTAMP() AS ETLDate,
      NULL AS SystemModstamp,
      NULL AS Reaction,
      CompanyCode AS Country,
      ROW_NUMBER() OVER (
          PARTITION BY CompanyCode, TxnKey, Decimal2, Decimal1
          ORDER BY date_id DESC
        ) AS rownum
    FROM
      newspage_hc_pb_staging
  )
WHERE
  rownum = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_keymessagesdetails AS
SELECT
  CONCAT_WS(
    '_', 'Newspage_HC', CompanyCode, TxnKey, Decimal2, Decimal1, PageNumber, ContentId
  ) AS KeyMessagesDetailsId,
  CONCAT_WS('_', TxnKey, Decimal2, Decimal1, PageNumber, ContentId) AS KeyMessagesDetailsSrcId,
  CONCAT_WS('_', 'Newspage_HC', CompanyCode, TxnKey, Decimal2, Decimal1) AS KeyMessagesId,
  CONCAT_WS('_', TxnKey, Decimal2, Decimal1) AS KeyMessagesSrcId,
  TO_TIMESTAMP(
    CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)
  ) AS LastModifiedDate,
  PageNumber,
  PageReaction AS PageReaction_LOV,
  NULL AS PageReaction,
  PageReactionRemark,
  PageDuration,
  'Newspage_HC' AS Source,
  SourceFile,
  FALSE AS IsDeleted,
  CURRENT_TIMESTAMP() AS CreatedDate,
  CURRENT_TIMESTAMP() AS ETLDate,
  CompanyCode AS Country
FROM
  newspage_hc_pb_staging;

CREATE OR REPLACE TEMPORARY VIEW newspage_hc_pb_presentation_stg_final AS
SELECT DISTINCT
  CONCAT_WS('_', Source, CompanyCode, TxnCode) AS PresentationId,
  CONCAT_WS('_', TxnCode) AS PresentationSrcId,
  NULL AS EndDate,
  NULL AS ExecProductId,
  NULL AS ExecProductSrcId,
  NULL AS SalesRepId,
  NULL AS SalesRepSrcId,
  NULL AS StartDate,
  CompanyCode AS Country,
  Source,
  CURRENT_TIMESTAMP() AS CreatedDate,
  NULL AS Description,
  TxnDesc AS PresentationName,
  NULL AS PresentationType,
  NULL AS PresentationType_LOV,
  NULL AS Status,
  NULL AS VaultDocId,
  NULL AS Brand,
  Brand AS Brand_LOV,
  CURRENT_TIMESTAMP() AS ETLDate,
  FALSE AS IsDeleted,
  TO_TIMESTAMP(
    CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)
  ) AS LastModifiedDate,
  SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  newspage_hc_pb_presentation_staging;