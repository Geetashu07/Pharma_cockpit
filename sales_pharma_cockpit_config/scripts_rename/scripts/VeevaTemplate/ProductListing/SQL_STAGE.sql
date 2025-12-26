CREATE OR REPLACE TEMP VIEW merge_final 
AS
SELECT * FROM (
   SELECT hashkey,
        DATE_FORMAT(CAST(LastModifiedDate as TIMESTAMP), 'yyyyMMdd') AS StartDate,
        concat(Source,'_', t2.Country, '_', ProductListingSrcId) AS ProductListingId,
        ProductListingSrcId,
        Currency,
        t2.Country,
        concat(Source,'_', t2.Country, '_', CreatedBySrcId) AS CreatedById,
        CreatedBySrcId,
        concat(Source,'_', t2.Country, '_', t1.AccountSrcId) AS AccountId,
        t1.AccountSrcId AS AccountSrcId,
        Comments,
        DeListedReason,
        concat(Source,'_', t2.Country, '_', ProductSrcId) AS ProductId,
        ProductSrcId,
        Status,
        IsDeleted,
        CreatedDate,
        Source,
        LastModifiedDate,
        SourceFile
  FROM dedupProductListing t1
  LEFT JOIN (SELECT DISTINCT AccountId, AccountSrcId, Country 
               FROM gold.account_2 
               WHERE IsLatest = 'true' and Source = 'Veeva') t2
    ON t1.AccountSrcId = t2.AccountSrcId
) WHERE Country in $countries