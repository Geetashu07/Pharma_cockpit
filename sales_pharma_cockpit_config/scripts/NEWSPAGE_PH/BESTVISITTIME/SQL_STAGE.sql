CREATE OR REPLACE TEMPORARY VIEW staging_bestvisittime AS
SELECT
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) AS AccountId,
    POSCode AS AccountSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, SalesRepCode) as SalesRepId,
    SalesRepCode as SalesRepSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode, WorkDay, SlotNumber) AS SlotId,
    WorkDay,
    CAST(AllDay AS TINYINT),
    StartTime,
    EndTime,
    CompanyCode AS Country,
    'Newspage_PH' as Source,
    CURRENT_TIMESTAMP() AS CreatedDate,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    Source_Filename AS SourceFile,
    NULL AS DQ,
    NULL AS DQR
FROM
    dedup_RB01_PARTNERPOS_BEST_VISIT_TIME;