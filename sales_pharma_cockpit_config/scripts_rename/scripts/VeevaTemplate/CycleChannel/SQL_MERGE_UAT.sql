create or replace temporary view merge_cyclechannel as
SELECT t1.*, p.PartitionCode FROM
( Select
CycleChannelId,
CycleChannelSrcId,
CycleId,
CycleSrcId,
Country,
Source,
BlitzCall,
ChannelCritera,
ChannelLabel,
ChannelLabel_LOV,
ChannelObject,
ChannelWeight,
CreatedDate,
CycleChannelName,
ExternalId,
Status,
VExternalId,
ETLDate,
IsDeleted,
LastModifiedDate,
SourceFile
from staging_cycleChannel
) AS t1
JOIN mart.partitions AS p
ON p.PartitionColumn1 = t1.Country AND p.PartitionColumn2 = t1.Source;

MERGE INTO uatgold.cycleChannel as TRG
USING 
merge_cyclechannel AS SRC 
ON TRG.CycleChannelId = SRC.CycleChannelId
AND TRG.country IN  $countries
AND TRG.Source = 'Veeva'
WHEN MATCHED THEN UPDATE SET 
CycleChannelId=SRC.CycleChannelId,
CycleChannelSrcId=SRC.CycleChannelSrcId,
CycleId=SRC.CycleId,
CycleSrcId=SRC.CycleSrcId,
Country=SRC.Country,
Source=SRC.Source,
BlitzCall=SRC.BlitzCall,
ChannelCritera=SRC.ChannelCritera,
ChannelLabel=SRC.ChannelLabel,
ChannelLabel_LOV=SRC.ChannelLabel_LOV,
ChannelObject=SRC.ChannelObject,
ChannelWeight=SRC.ChannelWeight,
CreatedDate=SRC.CreatedDate,
CycleChannelName=SRC.CycleChannelName,
ExternalId=SRC.ExternalId,
Status=SRC.Status,
VExternalId=SRC.VExternalId,
ETLDate=SRC.ETLDate,
IsDeleted=SRC.IsDeleted,
LastModifiedDate=SRC.LastModifiedDate,
SourceFile=SRC.SourceFile,
PartitionCode=SRC.PartitionCode

WHEN NOT MATCHED THEN INSERT
(
CycleChannelId,
CycleChannelSrcId,
CycleId,
CycleSrcId,
Country,
Source,
BlitzCall,
ChannelCritera,
ChannelLabel,
ChannelLabel_LOV,
ChannelObject,
ChannelWeight,
CreatedDate,
CycleChannelName,
ExternalId,
Status,
VExternalId,
ETLDate,
IsDeleted,
LastModifiedDate,
SourceFile,
PartitionCode
)
VALUES
(
SRC.CycleChannelId,
SRC.CycleChannelSrcId,
SRC.CycleId,
SRC.CycleSrcId,
SRC.Country,
SRC.Source,
SRC.BlitzCall,
SRC.ChannelCritera,
SRC.ChannelLabel,
SRC.ChannelLabel_LOV,
SRC.ChannelObject,
SRC.ChannelWeight,
SRC.CreatedDate,
SRC.CycleChannelName,
SRC.ExternalId,
SRC.Status,
SRC.VExternalId,
SRC.ETLDate,
SRC.IsDeleted,
SRC.LastModifiedDate,
SRC.SourceFile,
PartitionCode
)