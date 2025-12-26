create or replace temporary view dedup_veeva_salesorderitem AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC,date_inserted DESC) as ROWNUM,
Id AS SalesOrderItemSrcId,
IsDeleted AS IsDeleted,
CurrencyIsoCode AS CurrencyIsoCode,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
SystemModstamp AS SystemModstamp,
Order_vod__c AS SalesOrderScrId,
List_Amount_vod__c AS ListAmount,
Net_Amount_vod__c AS NetAmount,
Product_vod__c AS ExecProductSrcId,
Quantity_vod__c AS OrderItemQuantity,
Total_Discount_vod__c AS OrderItemDiscount,
Free_Goods_vod__c AS IsFreeGoods,
Delivery_Quantity_vod__c AS DeliveryItemQuantity,
RB_HasDiscount__c AS IsDiscounted,
RB_Product_Type__c AS ProductType,
Source_Filename AS SourceFile,
CurrencyIsoCode AS Currency
FROM LAND_veeva_salesorderitem
) as x

WHERE ROWNUM =1