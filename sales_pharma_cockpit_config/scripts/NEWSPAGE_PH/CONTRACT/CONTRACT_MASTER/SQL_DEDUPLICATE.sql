CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_CONTRACT_MASTER AS
SELECT
  *
FROM
  (
    SELECT
      *,
      row_number() OVER (
          PARTITION BY CompanyCode, PartnerCode, ContractCode, POSCode, TermCode
          ORDER BY date_id DESC, date_id_time DESC
        ) as rn
    FROM
      (
        SELECT
          CompanyCode,
          PartnerCode,
          ContractCode,
          POSCode,
          TermCode,
          ContractDesc,
          StartDate,
          EndDate,
          ContractStatus,
          TermDesc,
          POSName,
          NationalCode,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
          source_filename,
          '$source' AS Source
        FROM
          LAND_RB01_CONTRACT_MASTER
      )
  )
WHERE
  rn = 1;