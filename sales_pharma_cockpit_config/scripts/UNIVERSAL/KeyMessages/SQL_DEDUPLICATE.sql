create or replace temporary view dedup_keymessages AS
SELECT * FROM (
SELECT
    row_number() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(KeyMessagesSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(KeyMessagesSrcId),char(10),''),char(13),'')) as KeyMessagesSrcId,
isDeleted,
TRIM(REPLACE(REPLACE(UPPER(CallSrcId),char(10),''),char(13),'')) as CallSrcId,
Country,
TRIM(REPLACE(REPLACE(UPPER(ExecProductGroupSrcId),char(10),''),char(13),'')) as ExecProductGroupSrcId,
TRIM(REPLACE(REPLACE(UPPER(PresentationSrcId),char(10),''),char(13),'')) as PresentationSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
TRIM(REPLACE(REPLACE(UPPER(KeyMessageSrcId),char(10),''),char(13),'')) as KeyMessageSrcId,
Duration,
StartTime,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
DisplayOrder,
Segment,
AttendeeType,
Reaction as Reaction_LOV,
KeyMessage,
Source_Filename AS SourceFile,
CreatedDate,
CallDate,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
SystemModstamp,
'Universal' as Source,
current_timestamp() as ETLDate
FROM LAND_KeyMessages
) as x
WHERE ROWNUM =1