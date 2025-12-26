CREATE OR REPLACE TEMPORARY VIEW STAGE_PRICELISTACCOUNTASSIGNMENT AS
(
  SELECT
    concat_ws('_', 'Newspage_PH', CompanyCode, PriceListCode) AS PriceListId,
    PriceListCode AS PriceListSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    CompanyCode AS Country,
    'Newspage_PH' AS Source,
    Source_Filename AS SourceFile,
    current_timestamp() AS LastModifiedDate,
    current_timestamp() AS ETLDate,
    current_timestamp() AS CreatedDate
  FROM
    DEDUP_PRCLIST_CUST_ASSIGNMENT
);