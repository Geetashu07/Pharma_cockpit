CREATE OR REPLACE TEMPORARY VIEW stage_survey_dim AS
SELECT
  concat_ws('_', Source, CompanyCode, replace(SrvyCd, ' ', '')) AS SurveyId,
  replace(SrvyCd, ' ', '') AS SurveySrcId,
  SrvyDesc AS SurveyDescription,
  StartDate,
  EndDate,
  Status,
  CompanyCode AS Country,
  Source,
  current_timestamp() AS CreatedDate,
  current_timestamp() AS ETLDate,
  current_timestamp() AS LastModifiedDate,
  source_filename AS SourceFile,
  NULL AS DQ,
  NULL AS DQR
FROM
  (
    SELECT
      CompanyCode,
      SrvyCd,
      SrvyDesc,
      Status,
      StartDate,
      EndDate,
      Source,
      source_filename,
      row_number() OVER (
          PARTITION BY CompanyCode, SrvyCd
          ORDER BY date_id DESC, date_id_time DESC
        ) AS rn
    FROM
      dedup_RB01_DCC_CUST_ASSIGNMENT
  )
WHERE
  rn = 1;