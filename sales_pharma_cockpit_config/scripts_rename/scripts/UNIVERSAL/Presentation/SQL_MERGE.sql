MERGE INTO $environment.presentation as TRG
USING 
staging_presentation
 as SRC
ON TRG.PresentationSrcId = SRC.PresentationSrcId and TRG.Source='$source' and TRG.Country in $countries
WHEN MATCHED THEN
UPDATE SET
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
Source=SRC.Source,
ETLDate=SRC.ETLDate,
SourceFile=SRC.SourceFile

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
Source,
ETLDate,
SourceFile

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
SRC.Source,
SRC.ETLDate,
SRC.SourceFile
)