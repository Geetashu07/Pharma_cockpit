create or replace temporary view staging_cycleproduct  as  
select
current_timestamp() AS ETLDate,
cast('Veeva_IFCN_NA' AS STRING) AS Source,
SourceFile,
concat("Veeva_IFCN_NA_",c.Country,"_",CycleProductSrcId) AS CycleProductId,
CycleProductSrcId,
IsDeleted,
c.Country,
CycleName,
concat("Veeva_IFCN_NA_",c.Country,"_",CycleChannelSrcId) AS CycleChannelId,
CycleChannelSrcId,
Channel,
DetailGroupSrcId,
concat("Veeva_IFCN_NA_",c.Country,"_",ProductSrcId) AS ProductId,
ProductSrcId,
cast(ProductWeight AS double) AS ProductWeight,
CreatedDate,
LastModifiedDate

FROM dedup_cycleproduct a Left Join
(

Select Country,Source, CycleSrcId from $environment.sales_pharma_cockpit_gold.mart_Cycle 
Where Source = 'Veeva_IFCN_NA' 
) c
on a.CycleName = c.CycleSrcId
Where  c.Country in $countries and c.Source = 'Veeva_IFCN_NA' 
