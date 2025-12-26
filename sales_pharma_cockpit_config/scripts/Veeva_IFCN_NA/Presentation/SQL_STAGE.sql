create or replace temporary view staging_presentation as    
select   
SourceFile,
concat("Veeva_IFCN_NA_",Country, "_", PresentationSrcId) AS PresentationId,
PresentationSrcId,
IsDeleted,
PresentationName,
CreatedDate,
LastModifiedDate,
ExecProductSrcId,
concat("Veeva_IFCN_NA_)",Country, "_", ExecProductSrcId) AS ExecProductId,
Description,
PresentationType AS PresentationType_LOV,
Status,
EndDate,
StartDate,
VaultDocId,
Country,
SalesRepSrcId,
concat("Veeva_IFCN_NA_",Country, "_", SalesRepSrcId) AS SalesRepId,
cast("Veeva_IFCN_NA" as STRING) AS Source,
current_timestamp() as ETLDate


FROM dedup_presentation
where Country in $countries