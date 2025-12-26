CREATE OR REPLACE TEMPORARY VIEW DEDUP_DistributionAudit AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(DistAuditSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(DistAuditSrcId),char(10),''),char(13),'')) as DistAuditSrcId,
TRIM(REPLACE(REPLACE(UPPER(CallSrcId),char(10),''),char(13),'')) as CallSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
ActivityDateKey,
Country,
CreatedDate,
InStock,
IsAudited,
IsDeleted,
IsMSL,
IsNPD,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
MSLInStock,
MSLUnitsInStock,
NPDAvailOnShelf,
NPDDetailed,
NPDInStock,
NPDOrdered,
NPDUnitsInStock,
PictureTaken,
ReasonDesc,
Source_Filename AS SourceFile,
UnitsInStock,
FacingsSimple,
'Universal' as Source,
current_timestamp() as ETLDate
FROM land_DistributionAudit
)
WHERE rowNum =1;