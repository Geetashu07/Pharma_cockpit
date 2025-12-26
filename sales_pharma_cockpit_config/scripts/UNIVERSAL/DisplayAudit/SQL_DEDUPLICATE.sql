CREATE OR REPLACE TEMPORARY VIEW DEDUP_DisplayAudit AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(DisplayAuditSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(DisplayAuditSrcId),char(10),''),char(13),'')) as DisplayAuditSrcId,
ActivityDateKey,
TRIM(REPLACE(REPLACE(UPPER(CallSrcId),char(10),''),char(13),'')) as CallSrcId,
CLMPresentationId,
CLMPresentationName,
Country,
CreatedDate,
EndDate,
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
IsDeleted,
IsPrimaryDisplay,
IsSecondaryDisplay,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
Location,
PDBrandBlock,
PDEyeLevel,
PDOptionalFieldA,
PDShelfTray,
PDWithinCategory,
PictureTaken,
ReasonDesc,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
SDCTU,
SDFSDU,
SDOptionalFieldA,
SDOptionalFieldB,
SDShelfHang,
Source_Filename AS SourceFile,  
StartDate,
'Universal' as Source,
current_timestamp() as ETLDate
FROM land_DisplayAudit
)
WHERE rowNum =1
