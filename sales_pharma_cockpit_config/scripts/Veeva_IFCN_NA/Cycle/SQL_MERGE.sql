
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_cycle as TRG
USING 
( 

Select a.*,
concat("Veeva_IFCN_NA_",a.Country,"_",a.CycleSrcId) AS CycleId
From
staging_cycle a 
Where a.Source = 'Veeva_IFCN_NA' and  a.Country in $countries

)
AS SRC
ON TRG.CycleSrcId= SRC.CycleSrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CycleId=SRC.CycleId,
CycleSrcId=SRC.CycleSrcId,
IsDeleted=SRC.IsDeleted,
CycleName=SRC.CycleName,
CycleDescription=SRC.CycleDescription,
Country=SRC.Country,
Channel=SRC.Channel,
Channel_LOV=SRC.Channel_LOV,
Status_LOV=SRC.Status_LOV,
ExternalId=SRC.ExternalId,
StartDate=SRC.StartDate,
EndDate=SRC.EndDate,
OverReachedThreshold=SRC.OverReachedThreshold,
UnderReachedThreshold=SRC.UnderReachedThreshold,
DQ = SRC.DQ,
DQR =SRC.DQR,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate


WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CycleId,
CycleSrcId,
IsDeleted,
CycleName,
CycleDescription,
Country,
Channel,
Channel_LOV,
Status_LOV,
ExternalId,
StartDate,
EndDate,
OverReachedThreshold,
UnderReachedThreshold,
DQ,
DQR,
CreatedDate,
LastModifiedDate

)
VALUES
    (
	SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CycleId,
SRC.CycleSrcId,
SRC.IsDeleted,
SRC.CycleName,
SRC.CycleDescription,
SRC.Country,
SRC.Channel,
SRC.Channel_LOV,
SRC.Status_LOV,
SRC.ExternalId,
SRC.StartDate,
SRC.EndDate,
SRC.OverReachedThreshold,
SRC.UnderReachedThreshold,
SRC.DQ,
SRC.DQR,
SRC.CreatedDate,
SRC.LastModifiedDate
)
	