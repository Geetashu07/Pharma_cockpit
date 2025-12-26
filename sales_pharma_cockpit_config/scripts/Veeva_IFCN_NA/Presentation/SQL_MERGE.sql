MERGE INTO $environment.sales_pharma_cockpit_gold.mart_presentation as TRG
USING 
staging_presentation
 as SRC
ON TRG.PresentationSrcId = SRC.PresentationSrcId and TRG.Source='Veeva_IFCN_NA'and TRG.Source='Veeva_IFCN_NA' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
PresentationId=SRC.PresentationId,
PresentationSrcId=SRC.PresentationSrcId,
IsDeleted=SRC.IsDeleted,
PresentationName=SRC.PresentationName,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
ExecProductSrcId=SRC.ExecProductSrcId,
ExecProductId=SRC.ExecProductId,
Description=SRC.Description,
PresentationType_LOV=SRC.PresentationType_LOV,
Status=SRC.Status,
EndDate=SRC.EndDate,
StartDate=SRC.StartDate,
VaultDocId=SRC.VaultDocId,
Country=SRC.Country,
SalesRepSrcId=SRC.SalesRepSrcId,
SalesRepId=SRC.SalesRepId,
Source=SRC.Source,
ETLDate=SRC.ETLDate,
SourceFile=SRC.SourceFile,
DQ=NULL,
DQR=NULL


WHEN NOT MATCHED
THEN INSERT (
PresentationId,
PresentationSrcId,
IsDeleted,
PresentationName,
CreatedDate,
LastModifiedDate,
ExecProductSrcId,
ExecProductId,
Description,
PresentationType_LOV,
Status,
EndDate,
StartDate,
VaultDocId,
Country,
SalesRepSrcId,
SalesRepId,
Source,
ETLDate,
SourceFile,
DQ,
DQR

)
VALUES
(
SRC.PresentationId,
SRC.PresentationSrcId,
SRC.IsDeleted,
SRC.PresentationName,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ExecProductSrcId,
SRC.ExecProductId,
SRC.Description,
SRC.PresentationType_LOV,
SRC.Status,
SRC.EndDate,
SRC.StartDate,
SRC.VaultDocId,
SRC.Country,
SRC.SalesRepSrcId,
SRC.SalesRepId,
SRC.Source,
SRC.ETLDate,
SRC.SourceFile,
null,
null
)