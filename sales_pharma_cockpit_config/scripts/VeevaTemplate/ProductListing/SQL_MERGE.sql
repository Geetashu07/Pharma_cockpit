MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productlisting AS tgt
USING merge_final AS src
ON TGT.Hashkey = SRC.Hashkey AND
   TGT.StartDate = SRC.StartDate
WHEN MATCHED AND (TGT.Comments != SRC.Comments OR 
                  TGT.DeListedReason != SRC.DeListedReason OR 
                  TGT.Status != SRC.Status OR
                  TGT.IsDeleted != SRC.IsDeleted
                  )
THEN UPDATE
SET
  TGT.CreatedById = SRC.CreatedById,
  TGT.CreatedBySrcId = SRC.CreatedBySrcId,
  TGT.CreatedDate = SRC.CreatedDate,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.SourceFile = SRC.SourceFile,
  TGT.ETLdate = Current_timestamp(),
  TGT.DQ = null,
  TGT.DQR = null
WHEN NOT MATCHED THEN INSERT
(TGT.Hashkey
, TGT.StartDate
, TGT.ProductListingId
, TGT.ProductListingSrcId
, TGT.Country
, TGT.Currency
, TGT.CreatedDate
, TGT.CreatedById
, TGT.CreatedBySrcId
, TGT.AccountId
, TGT.AccountSrcId
, TGT.Comments
, TGT.DeListedReason
, TGT.ProductId
, TGT.ProductSrcId
, TGT.Status
, TGT.Source
, TGT.IsDeleted
, TGT.LastModifiedDate
, TGT.ETLDate
, TGT.SourceFile
)
VALUES
(SRC.Hashkey
, SRC.StartDate
, SRC.ProductListingId
, SRC.ProductListingSrcId
, SRC.Country
, SRC.Currency
, SRC.CreatedDate
, SRC.CreatedById
, SRC.CreatedBySrcId
, SRC.AccountId
, SRC.AccountSrcId
, SRC.Comments
, SRC.DeListedReason
, SRC.ProductId
, SRC.ProductSrcId
, SRC.Status
, SRC.Source
, SRC.IsDeleted
, SRC.LastModifiedDate
, current_timestamp()
, SRC.SourceFile);



CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT *,
       CASE WHEN TO_DATE(CAST(EndDate AS STRING), 'yyyyMMdd') > Current_date()
            THEN true
            ELSE false
            END AS IsLatest
FROM (
SELECT hashkey
     , startdate
     , coalesce(
            DATE_FORMAT(
                   DATE_SUB(
                          to_timestamp(
                                 CAST(nextStartDate AS STRING), 'yyyyMMdd'
                                     ),1
                          ), 'yyyyMMdd'
                      ), DATE_FORMAT(DATE_ADD(to_date(LastModifiedDate),730), 'yyyyMMdd')
              ) as EndDate
FROM (
       SELECT hashkey,
       startdate,
       LastModifiedDate,
       LAG(startDate,-1) OVER (PARTITION BY AccountSrcId, ProductSrcId, Country, Currency ORDER BY StartDate) AS nextStartDate --identify startdate of next record version
       FROM $environment.sales_pharma_cockpit_gold.mart_productlisting
));


MERGE INTO $environment.sales_pharma_cockpit_gold.mart_productlisting AS tgt
USING fix_end_dates AS src
ON TGT.Hashkey = SRC.Hashkey AND
   TGT.StartDate = SRC.StartDate
WHEN MATCHED THEN UPDATE
SET
TGT.EndDate = SRC.EndDate,
TGT.IsLatest = SRC.IsLatest