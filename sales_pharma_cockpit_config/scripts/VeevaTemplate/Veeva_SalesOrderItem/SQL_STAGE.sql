create or replace temporary view staging_SalesOrderItem_1 as 
select 
  SalesOrderItemSrcId as SalesOrderItemSrcId,
--   Country as Country,
  'Veeva' as Source,
  SourceFile as SourceFile,
  IsDeleted as IsDeleted,
  CreatedDate as CreatedDate,
  LastModifiedDate as LastModifiedDate,
  current_timestamp() as ETLDate,
  SalesOrderScrId as SalesOrderSrcId,
  ExecProductSrcId as ExecProductSrcId,
  ProductType as ProductType_LOV,
  null as ProductType,
  Currency as Currency,
  cast(round(cast(IsDiscounted AS double),0) as BOOLEAN) as IsDiscounted,
  cast(round(cast(IsFreeGoods AS double) ,0) as BOOLEAN) as IsFreeGoods,
  cast(ListAmount AS decimal(38,2)) AS ItemAmountGross,
  cast(OrderItemDiscount AS decimal(38,2)) as ItemAmountDiscount,
  cast(NetAmount AS decimal(38,2)) as ItemAmountNet,
  cast(OrderItemQuantity AS decimal(38,2)) as ItemQuantityOrdered,
  cast(DeliveryItemQuantity AS decimal(38,2)) - cast(OrderItemQuantity AS decimal(38,2)) as ItemQuantityFree,
  cast(DeliveryItemQuantity AS decimal(38,2)) as ItemQuantityDelivered
from dedup_veeva_salesorderitem;

create or replace temporary view staging_SalesOrderItem as 
select distinct
    s.*,
	concat('Veeva_',e.Country,'_',s.SalesOrderItemSrcId) as SalesOrderItemId,
	concat('Veeva_',e.Country,'_', s.SalesOrderSrcId) as SalesOrderId,
	concat('Veeva_',e.Country,'_', s.ExecProductSrcId) as ExecProductId,
    e.Country,
    e.DeliveryStatus_LOV,
    e.DeliveryStatus,
    e.orderDateKey    
from staging_SalesOrderItem_1 as s 
join $environment.sales_pharma_cockpit_gold.mart_SalesOrder as e on s.SalesOrderSrcId =e.SalesOrderSrcId and e.Source = "Veeva" and e.Country in $countries