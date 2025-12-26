CREATE OR REPLACE TEMPORARY VIEW staging_distributoraccount AS
SELECT
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) AS AccountId,
    POSCode AS AccountSrcId,
    PartnerCode AS DistributorCode,
    concat(PartnerCode, ': Newspage_PH_', CompanyCode, '_', AccountId) AS DistributorAccountId,
    concat_ws('_', PartnerCode, AccountId) AS DistributorAccountSrcId,
    DefaultDistributor AS DefaultDistributorFlag,
    CompanyCode AS Country,
    'Newspage_PH' as Source,
    CURRENT_TIMESTAMP() AS CreatedDate,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    Source_Filename AS SourceFile,
    NULL AS DQ,
    NULL AS DQR
FROM
    dedup_RB01_DIST_ACC_ID;