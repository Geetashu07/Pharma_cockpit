CREATE OR REPLACE TEMPORARY VIEW DEDUP_CYCLE AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(CycleSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(CycleSrcId),char(10),''),char(13),'')) as CycleSrcId,
StartDate,
EndDate,
CycleName,
CycleDescription,
Channel as Channel_LOV,
Status as Status_LOV,
ExternalId,
Country,
Source_Filename AS SourceFile,
IsDeleted,
CreatedDate,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
'Universal' as Source,
current_timestamp() as ETLDate
from LAND_Cycle
)
WHERE rowNum =1;