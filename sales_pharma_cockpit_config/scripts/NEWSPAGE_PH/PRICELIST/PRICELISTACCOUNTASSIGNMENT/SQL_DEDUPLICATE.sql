CREATE OR REPLACE TEMPORARY VIEW DEDUP_PRCLIST_CUST_ASSIGNMENT AS
(
  SELECT
    *
  FROM
    (
      SELECT
        CompanyCode,
        PriceListCode,
        POSCode,
        Source_Filename,
        row_number() OVER (
            PARTITION BY CompanyCode, PriceListCode, POSCode
            ORDER BY
              substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) DESC, -- date_id
              rtrim('.txt', right(Source_Filename, 10)) DESC -- date_id_time
          ) AS rn
      FROM
        LAND_RB01_PRCLIST_CUST_ASSIGNMENT
    )
  WHERE
    rn = 1
);