merge into $environment.sales_pharma_cockpit_gold.mart_SalesOrderItem as tgt using (
  select
    SalesOrderItemId, SalesOrderItemSrcId, Country, Source, SourceFile, IsDeleted, CreatedDate, LastModifiedDate, ETLDate, SalesOrderId, SalesOrderSrcId, ExecProductId, ExecProductSrcId, ProductType_LOV, ProductType, DeliveryStatus_LOV, DeliveryStatus, Currency, IsDiscounted, IsFreeGoods, ItemAmountGross, ItemAmountDiscount, ItemAmountNet, ItemQuantityOrdered, ItemQuantityFree, ItemQuantityDelivered, orderDateKey
  from staging_SalesOrderItem
  ) as src
on tgt.Source = 'Veeva' and tgt.Country = src.Country and tgt.Country in $countries and tgt.SalesOrderItemId=src.SalesOrderItemId
when matched then update set
  tgt.SalesOrderItemId=src.SalesOrderItemId, tgt.SalesOrderItemSrcId=src.SalesOrderItemSrcId, 
  tgt.Country=src.Country, tgt.Source=src.Source, tgt.SourceFile=src.SourceFile, tgt.IsDeleted=src.IsDeleted, 
  tgt.CreatedDate=src.CreatedDate, tgt.LastModifiedDate=src.LastModifiedDate, tgt.ETLDate=src.ETLDate, 
  tgt.SalesOrderId=src.SalesOrderId, tgt.SalesOrderSrcId=src.SalesOrderSrcId, tgt.ExecProductId=src.ExecProductId, 
  tgt.ExecProductSrcId=src.ExecProductSrcId, tgt.ProductType_LOV=src.ProductType_LOV, 
  tgt.DeliveryStatus_LOV=src.DeliveryStatus_LOV, tgt.Currency=src.Currency, tgt.IsDiscounted=src.IsDiscounted, 
  tgt.IsFreeGoods=src.IsFreeGoods, tgt.ItemAmountGross=src.ItemAmountGross, tgt.ItemAmountDiscount=src.ItemAmountDiscount, 
  tgt.ItemAmountNet=src.ItemAmountNet, tgt.ItemQuantityOrdered=src.ItemQuantityOrdered, tgt.ItemQuantityFree=src.ItemQuantityFree, 
  tgt.ItemQuantityDelivered=src.ItemQuantityDelivered, tgt.OrderDateKey=src.OrderDateKey,
tgt.DQ=NULL,
tgt.DQR=NULL

when not matched then insert (
  SalesOrderItemId, SalesOrderItemSrcId, Country, Source, SourceFile, IsDeleted, CreatedDate, LastModifiedDate, ETLDate, SalesOrderId, SalesOrderSrcId, ExecProductId, ExecProductSrcId, ProductType_LOV, ProductType,  DeliveryStatus_LOV, DeliveryStatus, Currency, IsDiscounted, IsFreeGoods, ItemAmountGross, ItemAmountDiscount, ItemAmountNet, ItemQuantityOrdered, ItemQuantityFree, ItemQuantityDelivered, OrderDateKey,
DQ,
DQR
)
values (
  src.SalesOrderItemId, src.SalesOrderItemSrcId, src.Country, src.Source, src.SourceFile, src.IsDeleted, src.CreatedDate, src.LastModifiedDate, src.ETLDate, src.SalesOrderId, src.SalesOrderSrcId, src.ExecProductId, src.ExecProductSrcId, src.ProductType_LOV, src.ProductType, src.DeliveryStatus_LOV, src.DeliveryStatus, src.Currency, src.IsDiscounted, src.IsFreeGoods, src.ItemAmountGross, src.ItemAmountDiscount, src.ItemAmountNet, src.ItemQuantityOrdered, src.ItemQuantityFree, src.ItemQuantityDelivered, src.OrderDateKey,
NULL,
NULL
)
