CREATE OR REPLACE TEMPORARY VIEW DEDUP_Detailing AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(DetailingSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(DetailingSrcId),char(10),''),char(13),'')) as DetailingSrcId,
ActivityDateKey,
TRIM(REPLACE(REPLACE(UPPER(CallAttendeeSrcId),char(10),''),char(13),'')) as CallAttendeeSrcId,
Country,
CreatedDate,
TRIM(REPLACE(REPLACE(UPPER(CycleSrcId),char(10),''),char(13),'')) as CycleSrcId,
DetailingAid,
DetailingCount,
DetailingSeconds,
DetailPriority as DetailPriority_LOV,
DetailType as DetailType_LOV,
DetailWeighting,
TRIM(REPLACE(REPLACE(UPPER(ExecPersonSrcId),char(10),''),char(13),'')) as ExecPersonSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecProductGroupSrcId),char(10),''),char(13),'')) as ExecProductGroupSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
IsDeleted,
IsParentCall,
LastModifiedDate,
NumHCPDetailed,
PeriodSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
SourceFile,
'Universal' as Source,
current_timestamp() as ETLDate
from LAND_Detailing
)
WHERE rowNum =1;