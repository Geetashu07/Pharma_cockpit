CREATE OR REPLACE TEMPORARY VIEW DEDUP_POSMAudit AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(POSMAuditSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(POSMAuditSrcId),char(10),''),char(13),'')) as POSMAuditSrcId,
ActivityDateKey,
TRIM(REPLACE(REPLACE(UPPER(CallSrcId),char(10),''),char(13),'')) as CallSrcId,
Country,
CreatedDate,
TRIM(REPLACE(REPLACE(UPPER(CycleSrcId),char(10),''),char(13),'')) as CycleSrcId,
EndDate,
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
IsAudited,
IsCompliant,
IsDeleted,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
PictureTaken,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
Source_Filename AS SourceFile,
StartDate,
'Universal' as Source,
current_timestamp() as ETLDate
FROM LAND_POSMAudit
)
WHERE rowNum =1;