CREATE OR REPLACE TEMPORARY VIEW DEDUP_PRCLIST_PRDCATA_ASSIGNMENT AS
(
  SELECT
    *
  FROM
    (
      SELECT
        CompanyCode,
        PriceListCode,
        ProductCatalogueCode,
        Source_Filename,
        row_number() OVER (
            PARTITION BY CompanyCode, PriceListCode, ProductCatalogueCode
            ORDER BY
              substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) DESC, -- date_id
              rtrim('.txt', right(Source_Filename, 10)) DESC -- date_id_time
          ) AS rn
      FROM
        LAND_RB01_PRCLIST_PRDCATA_ASSIGNMENT
    )
  WHERE
    rn = 1
);