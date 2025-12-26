create or replace temporary view staging_presentation as    
select   
SourceFile,
concat("Veeva_",Country, "_", PresentationSrcId) AS PresentationId,
PresentationSrcId,
IsDeleted,
PresentationName,
CreatedDate,
LastModifiedDate,
ExecProductSrcId,
concat("Veeva_",Country, "_", ExecProductSrcId) AS ExecProductId,
Description,
PresentationType AS PresentationType_LOV,
Status,
EndDate,
StartDate,
VaultDocId,
Country,
SalesRepSrcId,
concat("Veeva_",Country, "_", SalesRepSrcId) AS SalesRepId,
cast("Veeva" as STRING) AS Source,
current_timestamp() as ETLDate


FROM dedup_presentation
where Country in $countries