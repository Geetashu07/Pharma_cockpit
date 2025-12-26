MERGE INTO $environment.sales_pharma_cockpit_gold.mart_cycle AS TGT USING staging_cycle AS SRC
ON TGT.CycleId  = SRC.CycleId
AND TGT.Source = '$source'
AND TGT.Country in $countries
WHEN MATCHED THEN UPDATE SET
TGT.StartDate = SRC.StartDate ,
TGT.EndDate = SRC.EndDate ,
TGT.CycleName = SRC.CycleName ,
TGT.CycleDescription = SRC.CycleDescription ,
TGT.RouteType = SRC.RouteType ,
TGT.Channel_LOV = SRC.Channel_LOV ,
TGT.Status_LOV = SRC.Status_LOV ,
TGT.ExternalId = SRC.ExternalId ,
TGT.Country = SRC.Country ,
TGT.Source = SRC.Source ,
TGT.SourceFile = SRC.SourceFile ,
TGT.IsDeleted = SRC.IsDeleted ,
TGT.EditedByApp = SRC.EditedByApp,
TGT.CreatedDate = SRC.CreatedDate ,
TGT.LastModifiedDate = SRC.LastModifiedDate ,
TGT.ETLDate = SRC.ETLDate 
WHEN NOT MATCHED THEN INSERT
(
CycleId,
CycleSrcId,
StartDate,
EndDate,
CycleName,
CycleDescription,
RouteType,
Channel_LOV,
Status_LOV,
ExternalId,
Country,
Source,
SourceFile,
IsDeleted,
EditedByApp,
CreatedDate,
LastModifiedDate,
ETLDate
)
VALUES
(
CycleId,
CycleSrcId,
StartDate,
EndDate,
CycleName,
CycleDescription,
RouteType,
Channel_LOV,
Status_LOV,
ExternalId,
Country,
Source,
SourceFile,
IsDeleted,
EditedByApp,
CreatedDate,
LastModifiedDate,
ETLDate
);
