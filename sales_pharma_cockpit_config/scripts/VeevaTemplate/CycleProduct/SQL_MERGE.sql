MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CycleProduct as TRG
USING 

staging_cycleproduct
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
DQ=NULL,
DQR=NULL,
ExternalId= SRC.ExternalId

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
DQ,
DQR,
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
null,
null,
SRC.ExternalId
)
	














