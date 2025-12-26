CREATE OR REPLACE TEMPORARY VIEW DEDUP_PRCLIST_PRD_ASSIGNMENT AS
(
  SELECT
    *
  FROM
    (
      SELECT
        concat_ws('_', 'Newspage_PH', CompanyCode, PriceListCode) AS PriceListId,
        PriceListCode AS PriceListSrcId,
        CompanyCode AS Country,
        'Newspage_PH' AS Source,
        PriceListDesc,
        StartDate,
        EndDate,
        ImportedFromSAP,
        IsReturnPriceList,
        ReturnThresholdPerc,
        ThresholdValidationType,
        concat_ws('_', 'Newspage_PH', CompanyCode, ProductCode) AS ExecProductId,
        ProductCode AS ExecProductSrcId,
        UnitPrice,
        DiscountPerc,
        Source_Filename AS SourceFile,
        substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) AS date_id,
        rtrim('.txt', right(Source_Filename, 10)) AS date_id_time,
        row_number() OVER (
            PARTITION BY CompanyCode, PriceListCode, ProductCode
            ORDER BY
              substring(Source_Filename, instr(Source_Filename, 'date_id=') + 8, 8) DESC, -- date_id
              rtrim('.txt', right(Source_Filename, 10)) DESC -- date_id_time
          ) AS rn
      FROM
        LAND_RB01_PRCLIST_PRD_ASSIGNMENT
    )
  WHERE
    rn = 1
);