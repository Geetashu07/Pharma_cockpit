CREATE OR REPLACE TEMPORARY VIEW stage_activityimages AS
SELECT
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) as ExecAccountId,
    POSCode as ExecAccountSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, POSCode) as AccountId,
    POSCode as AccountSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, SalesRepCode) as SalesRepId,
    SalesRepCode as SalesRepSrcId,
    concat_ws('_', 'Newspage_PH', CompanyCode, VisitKey) as CallId,
    VisitKey as CallSrcId,
    ActivityType,
    ImageName,
    TO_TIMESTAMP(ImageDate, 'yyyy-MM-dd') as ImageDate,
    CAST(REPLACE(ImageDate, '-', '') AS INT) as ImageDateKey,
    CompanyCode as Country,
    'Newspage_PH' as Source,
    CURRENT_TIMESTAMP() as CreatedDate,
    CURRENT_TIMESTAMP() as ETLDate,
    CURRENT_TIMESTAMP() as LastModifiedDate,
    Source_Filename as SourceFile,
    null as DQ,
    null as DQR
FROM
    dedup_RB02_ACTIVITY_IMG_NAME
