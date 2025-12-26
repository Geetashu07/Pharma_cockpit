CREATE OR REPLACE TEMPORARY VIEW DEDUP_RB01_STKCHCK_CUST_ASSIGNMENT AS
(
  SELECT
    *
  FROM
    (
      SELECT
        CompanyCode,
        StoreCheckCode,
        StoreCheckDesc,
        Status,
        StartDate,
        EndDate,
        Location,
        POSCode,
        POSDesc,
        Source_Filename AS SourceFile,
        substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) as date_id,
        RTRIM('.txt', RIGHT(Source_Filename, 10)) as date_id_time,
        'Newspage_PH' As Source,
        ROW_NUMBER() OVER (
            PARTITION BY CompanyCode, StoreCheckCode, POSCode, Location
            ORDER BY
              substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) DESC, -- date_id
              RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC -- date_id_time
          ) as rn
      FROM
        LAND_RB01_STKCHCK_CUST_ASSIGNMENT
    )
  where
    rn = 1
)