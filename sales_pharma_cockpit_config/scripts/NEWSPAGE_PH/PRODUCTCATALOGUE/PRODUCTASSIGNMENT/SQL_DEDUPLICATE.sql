CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_PRDCATA_PRD_ASSIGNMENT AS
SELECT
  *
FROM
  (
    SELECT
      *,
      row_number() OVER (
          PARTITION BY CompanyCode, ProductCatalogueCode, ProductCode
          ORDER BY date_id DESC, date_id_time DESC
        ) AS rn
    FROM
      (
        SELECT
          CompanyCode,
          ProductCatalogueCode,
          ProductCatalogueDesc,
          StartDate,
          EndDate,
          ImportedFromSAP,
          NewCustomerFlag,
          ShortDesc,
          ProductCode,
          MinDiscPerc,
          MaxDiscPerc,
          MinFoc,
          MaxFoc,
          MaxRepDiscPerc,
          MinOrderQuantity,
          MaxOrderQuantity,
          ExcludeMinOrderValue,
          Txt1,
          Txt2,
          Txt3,
          Txt4,
          Txt5,
          Decimal1,
          Decimal2,
          Decimal3,
          Decimal4,
          Decimal5,
          substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) AS date_id,
          rtrim('.txt', right(Source_Filename, 10)) AS date_id_time,
          source_filename,
          '$source' AS Source
        FROM
          LAND_RB01_PRDCATA_PRD_ASSIGNMENT
      )
  )
WHERE
  rn = 1;