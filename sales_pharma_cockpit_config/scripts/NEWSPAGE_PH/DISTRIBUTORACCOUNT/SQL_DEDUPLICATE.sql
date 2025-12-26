CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_DIST_ACC_ID AS
SELECT
  *
FROM
(
    SELECT
        *,
        row_number() OVER (
            PARTITION BY CompanyCode, PartnerCode, AccountID, POSCode
            ORDER BY date_id DESC, date_id_time DESC
        ) AS rn
    FROM
    (
        SELECT
            CompanyCode,
            PartnerCode,
            PartnerName,
            POSCode,
            POSName,
            AccountID,
            DefaultDistributor,
            SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
            RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
            Source_Filename
        FROM
            LAND_RB01_DIST_ACC_ID
    )
)
WHERE
    rn = 1;