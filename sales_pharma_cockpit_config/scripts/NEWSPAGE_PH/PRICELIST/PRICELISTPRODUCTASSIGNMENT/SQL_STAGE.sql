
CREATE OR REPLACE TEMPORARY VIEW STAGE_PRICELIST AS
(
  SELECT
    *
  FROM
    (
      SELECT
        PriceListId,
        PriceListSrcId,
        Country,
        Source,
        CAST(StartDate AS DATE) AS StartDate,
        CAST(EndDate AS DATE) AS EndDate,
        PriceListDesc,
        if(ImportedFromSAP = 'Y', TRUE, FALSE) AS ImportedFromSAP,
        if(IsReturnPriceList = 'Y', TRUE, FALSE) AS IsReturnPriceList,
        ReturnThresholdPerc,
        ThresholdValidationType,
        DiscountPerc,
        SourceFile,
        current_timestamp() AS LastModifiedDate,
        current_timestamp() AS ETLDate,
        current_timestamp() AS CreatedDate,
        row_number() OVER (PARTITION BY PriceListId ORDER BY date_id DESC, date_id_time DESC) AS rn
      FROM
        DEDUP_PRCLIST_PRD_ASSIGNMENT
    )
  WHERE
    rn = 1
);

CREATE OR REPLACE TEMPORARY VIEW STAGE_PRICELISTPRODUCTASSIGNMENT AS
(
  SELECT
    PriceListId,
    PriceListSrcId,
    ExecProductId,
    ExecProductSrcId,
    Country,
    Source,
    CAST(UnitPrice AS DECIMAL(25, 4)) AS UnitPrice,
    SourceFile,
    current_timestamp() AS LastModifiedDate,
    current_timestamp() AS ETLDate,
    current_timestamp() AS CreatedDate
  FROM
    DEDUP_PRCLIST_PRD_ASSIGNMENT
);