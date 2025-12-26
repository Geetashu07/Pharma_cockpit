CREATE OR REPLACE TEMPORARY VIEW dedup_RB02_CONTRACT_DETAIL AS
SELECT
  *
FROM
  (
    SELECT
      *,
      row_number() OVER (
          PARTITION BY CompanyCode, TxnKey, TermCode
          ORDER BY date_id DESC, date_id_time DESC
        ) as rn
    FROM
      (
        SELECT
          CompanyCode,
          TxnKey,
          PartnerCode,
          ContractCode,
          POSCode,
          TermCode,
          SalesRepCode,
          VisitKey,
          ContractSignDate,
          TermDesc,
          TermAgreementStatus,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
          source_filename,
          '$source' AS Source
        FROM
          LAND_RB02_CONTRACT_DETAIL
      )
  )
WHERE
  rn = 1;