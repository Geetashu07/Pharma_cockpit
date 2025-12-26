create or replace temporary view staging_presentation as    
select   
SourceFile,
concat(Source,"_",Country, "_", PresentationSrcId) AS PresentationId,
PresentationSrcId,
IsDeleted,
PresentationName,
CreatedDate,
LastModifiedDate,
ExecProductSrcId,
concat(Source,"_",Country, "_", ExecProductSrcId) AS ExecProductId,
Description,
PresentationType AS PresentationType_LOV,
Status,
EndDate,
StartDate,
VaultDocId,
Country,
Source,
coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'),date_id) as DATE_ID,
ETLDate
FROM dedup_presentation
where Country in $countries