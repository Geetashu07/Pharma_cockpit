create or replace temporary view merge_cycle as
SELECT t1.*,p.PartitionCode FROM
(SELECT CycleId, CycleSrcId, EndDate, StartDate, Country, Source, Channel, Channel_LOV, CreatedDate, CycleDescription, CycleName, ExternalId, OverReachedThreshold, cast(null as string) as Status, Status_LOV, UnderReachedThreshold, ETLDate, IsDeleted, LastModifiedDate, SourceFile FROM staging_cycle) AS t1
JOIN mart.partitions AS p
ON p.PartitionColumn1 = t1.Country AND p.PartitionColumn2 = t1.Source;

MERGE INTO uatgold.cycle as TRG
USING 
merge_cycle
AS SRC
ON TRG.CycleSrcId= SRC.CycleSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
CycleId=SRC.CycleId,
CycleSrcId=SRC.CycleSrcId,
EndDate=SRC.EndDate,
StartDate=SRC.StartDate,
Country=SRC.Country,
Source=SRC.Source,
Channel=SRC.Channel,
Channel_LOV=SRC.Channel_LOV,
CreatedDate=SRC.CreatedDate,
ExternalId=SRC.ExternalId,
CycleDescription=SRC.CycleDescription,
CycleName=SRC.CycleName,
OverReachedThreshold=SRC.OverReachedThreshold,
Status=SRC.Status,
Status_LOV=SRC.Status_LOV,
UnderReachedThreshold=SRC.UnderReachedThreshold,
ETLDate=SRC.ETLDate,
IsDeleted=SRC.IsDeleted,
LastModifiedDate=SRC.LastModifiedDate,
SourceFile=SRC.SourceFile,
PartitionCode=SRC.PartitionCode

WHEN NOT MATCHED
THEN INSERT 
    (
CycleId,
CycleSrcId,
EndDate,
StartDate,
Country,
Source,
Channel,
Channel_LOV,
CreatedDate,
ExternalId,
CycleDescription,
CycleName,
OverReachedThreshold,
Status,
Status_LOV,
UnderReachedThreshold,
ETLDate,
IsDeleted,
LastModifiedDate,
SourceFile,
PartitionCode
)
VALUES
(
SRC.CycleId,
SRC.CycleSrcId,
SRC.EndDate,
SRC.StartDate,
SRC.Country,
SRC.Source,
SRC.Channel,
SRC.Channel_LOV,
SRC.CreatedDate,
SRC.ExternalId,
SRC.CycleDescription,
SRC.CycleName,
SRC.OverReachedThreshold,
SRC.Status,
SRC.Status_LOV,
SRC.UnderReachedThreshold,
SRC.ETLDate,
SRC.IsDeleted,
SRC.LastModifiedDate,
SRC.SourceFile,
SRC.PartitionCode
)