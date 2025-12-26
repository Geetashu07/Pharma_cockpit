CREATE OR REPLACE TEMPORARY VIEW staging_CyclePlanTargetFrequency AS
(
  WITH Staging_CyclePlanTargetFrequency AS (
    SELECT
      sha1(
        CONCAT_WS('_', 'Newspage_PH', CompanyCode, CyclePlanCd, AssType, AssCd, TargetType)
      ) AS CyclePlanTarget_HashKey,
      CONCAT_WS('_', 'Newspage_PH', CompanyCode, CyclePlanCd) AS CycleId,
      CyclePlanCd AS CycleSrcId,
      CompanyCode AS Country,
      'Newspage_PH' AS Source,
      AssType,
      AssCd,
      TargetType,
      CAST(TargetValue AS DECIMAL(20, 3)) AS TargetValue,
      date_id,
      TO_TIMESTAMP(date_id, 'yyyyMMdd') AS CreatedDate,
      TO_TIMESTAMP(date_id, 'yyyyMMdd') AS LastModifiedDate,
      CURRENT_TIMESTAMP() AS ETLDate,
      SourceFile
    FROM
      dedup_CyclePlanTargetFrequency
        UNPIVOT (
          TargetValue FOR TargetType IN (
            F2FVisitTarget,
            MercTarget,
            SurveyTarget,
            OrderAfterF2FTarget,
            RemoteCallTarget,
            DetailingTarget
          )
        ) AS Unpvt
  )
  SELECT
    Staging_CyclePlanTargetFrequency.*,
    CASE
      WHEN staging_cycle.RouteType = 'O' THEN 'Sales Team'
      WHEN staging_cycle.RouteType = 'T' THEN 'Telesales Team'
      WHEN staging_cycle.RouteType = 'M' THEN 'Detailing Team '
      ELSE NULL
    END AS SalesTeamName
  FROM
    Staging_CyclePlanTargetFrequency
      LEFT JOIN staging_cycle -- This view is joined to derive SalesTeamName from RouteType column
        ON staging_cycle.CycleId = Staging_CyclePlanTargetFrequency.CycleId
)