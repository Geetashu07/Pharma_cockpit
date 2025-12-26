create or replace temporary view dedup_cycleproduct AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS CycleProductSrcId,
IsDeleted AS IsDeleted,
NULL AS Country, --no country col
Cycle_vod__c AS CycleName,
Cycle_Channel_vod__c AS CycleChannelSrcId,
Channel_Label_vod__c AS Channel,
Detail_Group_vod__c AS DetailGroupSrcId,
Product_vod__c AS ProductSrcId,
Product_Weight_vod__c AS ProductWeight,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate
FROM LAND_cycleproduct

) as x

WHERE ROWNUM =1