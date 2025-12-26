CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_PARTNERPOS_BEST_VISIT_TIME AS
SELECT * FROM (
SELECT
    *
FROM (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY CompanyCode, POSCode, WorkDay
            ORDER BY StartTime
        ) AS SlotNumber,

        ROW_NUMBER() OVER (
            PARTITION BY CompanyCode, POSCode, WorkDay, 
                         DENSE_RANK() OVER (
                             PARTITION BY CompanyCode, POSCode, WorkDay
                             ORDER BY StartTime
                         )
            ORDER BY StartTime, EndTime, date_id DESC, date_id_time DESC
        ) AS rn

    FROM (
        SELECT
            CompanyCode,
            PartnerCode,
            PartnerName,
            POSCode,
            POSName,
            SalesRepCode,
            SalesRepName,
            WorkDay,
            AllDay,
            StartTime,
            EndTime,
            MAX(CASE WHEN AllDay = '0' THEN 1 ELSE 0 END) OVER (
                PARTITION BY CompanyCode, POSCode, WorkDay
            ) AS has_allday_0,
            SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
            RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
            Source_Filename
        FROM LAND_RB01_PARTNERPOS_BEST_VISIT_TIME
    ) t
    WHERE has_allday_0 = 0 OR AllDay = '0'
) t2
ORDER BY 
    CompanyCode, POSCode,
    CASE WorkDay
        WHEN 'Mon' THEN 1
        WHEN 'Tue' THEN 2
        WHEN 'Wed' THEN 3
        WHEN 'Thu' THEN 4
        WHEN 'Fri' THEN 5
        WHEN 'Sat' THEN 6
        WHEN 'Sun' THEN 7
    END,
    SlotNumber,
    rn
) 
WHERE rn = 1