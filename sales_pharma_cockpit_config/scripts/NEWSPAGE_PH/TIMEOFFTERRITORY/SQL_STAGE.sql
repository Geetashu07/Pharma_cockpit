CREATE OR REPLACE TEMPORARY VIEW staging_timeoff AS
SELECT
  CONCAT_WS('_', Source, CompanyCode, VisitKey) AS TOTId,
  VisitKey AS TOTSrcId,
  CONCAT_WS('_', Source, CompanyCode, SalesRepCode) AS SalesRepId,
  SalesRepCode AS SalesRepSrcId,
  CAST(REPLACE(VisitDate, '-', '') AS INT) AS TimeOffDateKey,
  TO_TIMESTAMP(VisitDate) AS TimeOffDate,
  CompanyCode AS Country,
  Source,
  SourceFile,
  false AS IsDeleted,
  CURRENT_TIMESTAMP() as LastModifiedDate,
  CURRENT_TIMESTAMP() as ETLDate,
  TO_TIMESTAMP(
    CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)
  ) AS CreatedDate,
  VisitCycleCode AS ReasonCode,
  VisitCycleDesc AS ReasonDesc_LOV,
  NULL AS TimeOffDesc,
  ARRAY_MIN(
    ARRAY(
      IF(
        ScheduleStartTime = ScheduleEndTime,
        8.0,
        TIMESTAMPDIFF(
          MINUTE,
          TO_TIMESTAMP(ScheduleStartTime, 'yyyy-MM-dd HH:mm:ss'),
          TO_TIMESTAMP(ScheduleEndTime, 'yyyy-MM-dd HH:mm:ss')
        )
        / 60.0
      ),
      8.0
    )
  )
  / 8.0 AS TimeOffDuration,
  ARRAY_MIN(
    ARRAY(
      IF(
        ScheduleStartTime = ScheduleEndTime,
        8,
        TIMESTAMPDIFF(
          HOUR,
          TO_TIMESTAMP(ScheduleStartTime, 'yyyy-MM-dd HH:mm:ss'),
          TO_TIMESTAMP(ScheduleEndTime, 'yyyy-MM-dd HH:mm:ss')
        )
      ),
      8
    )
  ) AS HoursOff,
  NULL AS Comment
FROM
  dedup_RB01_VISITPLAN
WHERE
  VisitCycleType = 'O'
  AND OperationFlag = 'R';

CREATE OR REPLACE TEMPORARY VIEW staging_timeoff_deleted AS
SELECT
  CONCAT_WS('_', Source, CompanyCode, VisitKey) AS TOTId,
  CompanyCode AS Country,
  Source
FROM
  (
    SELECT
      ROW_NUMBER() OVER (PARTITION BY CompanyCode, VisitKey ORDER BY date_id DESC) rownum_deleted,
      *
    FROM
      dedup_RB01_VISITPLAN
    WHERE
      VisitCycleType = 'O'
      AND OperationFlag = 'D'
  )
WHERE
  rownum_deleted = 1;

CREATE OR REPLACE TEMPORARY VIEW staging_timeoff_last_visitkey_date AS
SELECT
  TOTId,
  TOTSrcId,
  SalesRepId,
  SalesRepSrcId,
  TimeOffDateKey,
  TimeOffDate,
  Country,
  Source,
  SourceFile,
  IsDeleted,
  LastModifiedDate,
  ETLDate,
  CreatedDate,
  ReasonCode,
  ReasonDesc_LOV,
  TimeOffDesc,
  TimeOffDuration,
  HoursOff,
  Comment
FROM
  (
    SELECT
      *,
      ROW_NUMBER() OVER (PARTITION BY TOTId order by CreatedDate DESC) rn
    FROM
      staging_timeoff
  )
WHERE
  rn = 1