CREATE OR REPLACE TEMPORARY VIEW newspage_ph_pb_staging AS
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
  IF(TRIM(dtl.Response1) = "", null, dtl.Response1) AS Response1,
  IF(TRIM(dtl.Response2) = "", null, dtl.Response2) AS Response2,
  IF(TRIM(dtl.Response3) = "", null, dtl.Response3) AS Response3,
  IF(TRIM(dtl.Response4) = "", null, dtl.Response4) AS Response4,
  IF(TRIM(dtl.Response5) = "", null, dtl.Response5) AS Response5,
  IF(TRIM(dtl.Response6) = "", null, dtl.Response6) AS Response6,
  dtl.SourceFile,
  dtl.date_id
FROM newspage_ph_pb_header AS hdr
INNER JOIN newspage_ph_pb_details AS dtl ON hdr.TxnKey = dtl.TxnKey AND hdr.CompanyCode = dtl.CompanyCode;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_pb_presentation_staging AS
SELECT *
FROM (
  SELECT
    CompanyCode,
    TxnCode,
    TxnDesc,
    Brand,
    SourceFile,
    date_id,
    Source,
    ROW_NUMBER() OVER (PARTITION BY CompanyCode, TxnCode ORDER BY date_id DESC) AS rownum
  FROM newspage_ph_pb_staging
) AS base
WHERE rownum = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_keymessages AS
SELECT *
FROM (
  SELECT
    CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnKey, Decimal2, Decimal1) AS KeyMessagesId,
    CONCAT_WS('_', TxnKey, Decimal2, Decimal1) AS KeyMessagesSrcId,
    false AS IsDeleted,
    CONCAT('Newspage_PH_', CompanyCode, '_', POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    CONCAT_WS('_', Source, CompanyCode, VisitKey) AS CallId,
    VisitKey AS CallSrcId,
    null AS ExecProductGroupSrcId,
    null AS ExecProductGroupId,
    null AS ExecProductSrcId,
    null AS ExecProductId,
    CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnCode) AS PresentationId,
    CONCAT_WS('_', TxnCode) AS PresentationSrcId,
    null AS KeyMessageSrcId,
    null AS KeyMessageId,
    KeyMessage,
    -- CONCAT(DATE_FORMAT(TimeInHdr, 'y'), DATE_FORMAT(TimeInHdr, 'LL'), DATE_FORMAT(TimeInHdr, 'dd')) as CallDate,
    TimeInHdr AS CallDate,
    CURRENT_TIMESTAMP() AS CreatedDate,
    TO_TIMESTAMP(
      CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS date)
    ) AS LastModifiedDate,
    null AS Reaction_LOV,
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
    null AS Segment,
    null AS StartTime,
    null AS DisplayOrder,
    DATEDIFF(
      SECOND, TO_TIMESTAMP(TimeInDtl, 'yyyy-MM-dd HH:mm:ss'), TO_TIMESTAMP(TimeOutDtl, 'yyyy-MM-dd HH:mm:ss')
    ) AS Duration,
    'Newspage_PH' AS Source,
    SourceFile,
    CURRENT_TIMESTAMP() AS ETLDate,
    null AS SystemModstamp,
    null AS Reaction,
    CompanyCode AS Country,
    ROW_NUMBER() OVER (PARTITION BY CompanyCode, TxnKey, Decimal2, Decimal1 ORDER BY date_id DESC) AS rownum
  FROM newspage_ph_pb_staging
)
WHERE rownum = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_keymessagesdetails AS
SELECT
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnKey, Decimal2, Decimal1, PageNumber, ContentId) AS KeyMessagesDetailsId,
  CONCAT_WS('_', TxnKey, Decimal2, Decimal1, PageNumber, ContentId) AS KeyMessagesDetailsSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, TxnKey, Decimal2, Decimal1) AS KeyMessagesId,
  CONCAT_WS('_', TxnKey, Decimal2, Decimal1) AS KeyMessagesSrcId,
  TO_TIMESTAMP(
    CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS date)
  ) AS LastModifiedDate,
  PageNumber,
  PageReaction AS PageReaction_LOV,
  null AS PageReaction,
  PageReactionRemark,
  PageDuration,
  'Newspage_PH' AS Source,
  SourceFile,
  false AS IsDeleted,
  CURRENT_TIMESTAMP() AS CreatedDate,
  CURRENT_TIMESTAMP() AS ETLDate,
  CompanyCode AS Country
FROM newspage_ph_pb_staging;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_pb_presentation_stg_final AS
SELECT DISTINCT
  CONCAT_WS('_', Source, CompanyCode, TxnCode) AS PresentationId,
  CONCAT_WS('_', TxnCode) AS PresentationSrcId,
  null AS EndDate,
  null AS ExecProductId,
  null AS ExecProductSrcId,
  null AS SalesRepId,
  null AS SalesRepSrcId,
  null AS StartDate,
  CompanyCode AS Country,
  Source,
  CURRENT_TIMESTAMP() AS CreatedDate,
  null AS Description,
  TxnDesc AS PresentationName,
  null AS PresentationType,
  null AS PresentationType_LOV,
  null AS Status,
  null AS VaultDocId,
  null AS Brand,
  Brand AS Brand_LOV,
  CURRENT_TIMESTAMP() AS ETLDate,
  false AS IsDeleted,
  TO_TIMESTAMP(
    CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS date)
  ) AS LastModifiedDate,
  SourceFile,
  null AS DQ,
  null AS DQR
FROM newspage_ph_pb_presentation_staging;
