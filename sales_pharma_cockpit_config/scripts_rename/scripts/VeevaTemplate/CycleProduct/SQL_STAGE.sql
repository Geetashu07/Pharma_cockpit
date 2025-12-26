create or replace temporary view staging_cycleproduct  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
concat("Veeva_",Country,"_",CycleProductSrcId) AS CycleProductId,
CycleProductSrcId,
IsDeleted,
Country,
CycleName,
concat("Veeva_",Country,"_",CycleChannelSrcId) AS CycleChannelId,
CycleChannelSrcId,
Channel,
DetailGroupSrcId,
concat("Veeva_",Country,"_",ProductSrcId) AS ProductId,
ProductSrcId,
cast(ProductWeight AS double) AS ProductWeight,
CreatedDate,
LastModifiedDate,
ExternalId

FROM dedup_cycleproduct
where Country in $countries