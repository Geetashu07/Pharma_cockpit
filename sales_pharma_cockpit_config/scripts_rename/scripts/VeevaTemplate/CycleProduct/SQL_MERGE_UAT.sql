create or replace temporary view merge_cycleproduct  as
SELECT t1.*, p.PartitionCode FROM
( Select
CycleProductId, 
CycleProductSrcId, 
CycleChannelId, 
CycleChannelSrcId, 
Country, 
Source, 
Channel, 
CreatedDate, 
CycleName, 
DetailGroupSrcId, 
ProductId, 
ProductSrcId, 
ProductWeight, 
ETLDate, 
IsDeleted, 
LastModifiedDate, 
SourceFile,
ExternalId

from staging_cycleproduct
) AS t1
JOIN mart.partitions AS p
ON p.PartitionColumn1 = t1.Country AND p.PartitionColumn2 = t1.Source;

MERGE INTO uatgold.CycleProduct as TRG
USING 
merge_cycleproduct
AS SRC
ON TRG.CycleProductSrcId= SRC.CycleProductSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CycleProductId=SRC.CycleProductId,
CycleProductSrcId=SRC.CycleProductSrcId,
IsDeleted=SRC.IsDeleted,
Country=SRC.Country,
CycleName=SRC.CycleName,
CycleChannelId=SRC.CycleChannelId,
CycleChannelSrcId=SRC.CycleChannelSrcId,
Channel=SRC.Channel,
DetailGroupSrcId=SRC.DetailGroupSrcId,
ProductId=SRC.ProductId,
ProductSrcId=SRC.ProductSrcId,
ProductWeight=SRC.ProductWeight,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
PartitionCode=SRC.PartitionCode,
ExternalId=SRC.ExternalId

WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CycleProductId,
CycleProductSrcId,
IsDeleted,
Country,
CycleName,
CycleChannelId,
CycleChannelSrcId,
Channel,
DetailGroupSrcId,
ProductId,
ProductSrcId,
ProductWeight,
CreatedDate,
LastModifiedDate,
PartitionCode,
ExternalId

)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CycleProductId,
SRC.CycleProductSrcId,
SRC.IsDeleted,
SRC.Country,
SRC.CycleName,
SRC.CycleChannelId,
SRC.CycleChannelSrcId,
SRC.Channel,
SRC.DetailGroupSrcId,
SRC.ProductId,
SRC.ProductSrcId,
SRC.ProductWeight,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.PartitionCode,
SRC.ExternalId
)