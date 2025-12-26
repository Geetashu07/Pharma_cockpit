CREATE OR REPLACE TEMPORARY VIEW dedup_RB02_ACTIVITY_IMG_NAME AS
SELECT
  *
FROM
(
    SELECT
        *,
        row_number() OVER (
            PARTITION BY CompanyCode, VisitKey, ImageName
            ORDER BY date_id DESC, date_id_time DESC
        ) as rn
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
            VisitKey,
            ActivityType,
            ImageName,
            ImageDate,
            SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
            RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
            Source_Filename
        FROM
            LAND_RB02_ACTIVITY_IMG_NAME
  )
)
WHERE
    rn = 1;

