create or replace temporary view dedup_presentation AS
SELECT * FROM (
Select
    row_number() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(PresentationSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
    TRIM(REPLACE(REPLACE(UPPER(PresentationSrcId),char(10),''),char(13),'')) as PresentationSrcId
    ,PresentationType
    ,Country
    ,Source_Filename AS SourceFile
    ,IsDeleted
    ,PresentationName
    ,TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId
    ,Description
    ,Status
    ,CreatedDate
    ,LastModifiedDate
    ,SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id
    ,StartDate
    ,EndDate
    ,VaultDocId
	,'Universal' as Source
    ,current_timestamp() as ETLDate
FROM Land_Presentation ) as x
WHERE ROWNUM = 1