CREATE OR REPLACE TEMPORARY VIEW STAGING_CYCLE AS
SELECT
CONCAT_WS('_', Source, Country, CycleSrcId) AS CycleId,
CycleSrcId,
StartDate,
EndDate,
CycleName,
CycleDescription,
'O' AS RouteType,
Channel_LOV,
Status_LOV,
ExternalId,
coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'),date_id) as DATE_ID,
Country,
Source,
SourceFile,
IsDeleted,
0 as EditedByApp,
CreatedDate,
LastModifiedDate,
ETLDate
FROM DEDUP_CYCLE;
