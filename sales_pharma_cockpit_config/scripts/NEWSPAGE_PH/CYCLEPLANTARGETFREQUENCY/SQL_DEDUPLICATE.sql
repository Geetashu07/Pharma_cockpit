CREATE OR REPLACE TEMPORARY VIEW dedup_CyclePlanTargetFrequency AS
SELECT
  *
FROM
  (
    SELECT
      *,
      ROW_NUMBER() OVER (
          PARTITION BY CyclePlanCd, CompanyCode, AssType, AssCd
          ORDER BY date_id DESC
        ) AS rn
    FROM
      (
        SELECT
          CompanyCode,
          CyclePlanCd,
          AssType,
          AssCd,
          F2FVisitTarget,
          MercTarget,
          SurveyTarget,
          OrderAfterF2FTarget,
          RemoteCallTarget,
          DetailingTarget,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
          source_filename AS SourceFile
        FROM
          LAND_RB01_CyclePlanTargetFrequency
      )
  )
WHERE
  rn = 1