create or replace temporary view staging_uniqueuserterritoryhistory
as
select * from 
(
SELECT  s.*,
coalesce(r.Name,"-1") AS OrderType_LOV,
cast(null as STRING) as OrderType,
t1.SalesTerritoryId,
t1.SalesTerritorySrcId,
--t1.UserTerritoryId,
ROW_NUMBER() OVER(PARTITION by s.SalesOrderId, s.SalesRepId ORDER BY t1.UserTerritoryId desc) as rn
from 
staging_veeva_salesorder as s
LEFT JOIN staging_recordtype as r on s.RecordTypeId = r.Id 
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_UserTerritoryHistory_2 t1 
  on s.SalesRepId = t1.SalesRepId
  and s.OrderDateKey >= coalesce(t1.startdate,0) 
  and s.OrderDateKey <= coalesce(t1.enddate,99999999) 
  and t1.Source = 'Veeva' 
  and t1.Country in $countries
)
where rn=1
;

merge into $environment.sales_pharma_cockpit_gold.mart_SalesOrder as tgt using (
  select
    SalesOrderId, SalesOrderSrcId, Country, Source, SourceFile, IsDeleted, CreatedDate, LastModifiedDate, ETLDate, OrderDateKey, DeliveryDateKey, ExecAccountId, ExecAccountSrcId, CallId, CallSrcId, WholesalerId, WholesalerSrcId, SalesRepId, SalesRepSrcId, SalesTerritoryId, SalesTerritorySrcId, DeliveryStatus_LOV, DeliveryStatus, OrderType_LOV, OrderType, Currency, BillingAddressLine1, BillingAddressLine2, BillingCity, BillingCountry, BillingPostalCode, BillingState, ShipAddressLine1, ShipAddressLine2, ShipCity, ShipCountry, ShipPostalCode, ShipState, CustPONumber, ExternalDeliveryId, ExternalOrderId, RB_Distributor_Discount_Amount__c, OrderAmountGross, OrderAmountDiscount, OrderAmountNet, OrderQuantityOrdered, OrderQuantityFree, OrderQuantityDelivered, InvoiceNumber--UserTerritoryId,
  from staging_uniqueuserterritoryhistory
  ) as src
on tgt.Source='Veeva' and tgt.Country in $countries and tgt.Country = SRC.Country and tgt.SalesOrderId=src.SalesOrderId
when matched then update set
  tgt.SalesOrderId=src.SalesOrderId, tgt.SalesOrderSrcId=src.SalesOrderSrcId, tgt.Country=src.Country, tgt.Source=src.Source, tgt.SourceFile=src.SourceFile, tgt.IsDeleted=src.IsDeleted, tgt.CreatedDate=src.CreatedDate, tgt.LastModifiedDate=src.LastModifiedDate, tgt.ETLDate=src.ETLDate, tgt.OrderDateKey=src.OrderDateKey, tgt.DeliveryDateKey=src.DeliveryDateKey, tgt.ExecAccountId=src.ExecAccountId, tgt.ExecAccountSrcId=src.ExecAccountSrcId, tgt.CallId=src.CallId, tgt.CallSrcId=src.CallSrcId, tgt.WholesalerId=src.WholesalerId, tgt.WholesalerSrcId=src.WholesalerSrcId, tgt.SalesRepId=src.SalesRepId, tgt.SalesRepSrcId=src.SalesRepSrcId, tgt.SalesTerritoryId=src.SalesTerritoryId, tgt.SalesTerritorySrcId=src.SalesTerritorySrcId, tgt.DeliveryStatus_LOV=src.DeliveryStatus_LOV, tgt.OrderType_LOV=src.OrderType_LOV, tgt.Currency=src.Currency, tgt.BillingAddressLine1=src.BillingAddressLine1, tgt.BillingAddressLine2=src.BillingAddressLine2, tgt.BillingCity=src.BillingCity, tgt.BillingCountry=src.BillingCountry, tgt.BillingPostalCode=src.BillingPostalCode, tgt.BillingState=src.BillingState, tgt.ShipAddressLine1=src.ShipAddressLine1, tgt.ShipAddressLine2=src.ShipAddressLine2, tgt.ShipCity=src.ShipCity, tgt.ShipCountry=src.ShipCountry, tgt.ShipPostalCode=src.ShipPostalCode, tgt.ShipState=src.ShipState, tgt.CustPONumber=src.CustPONumber, tgt.ExternalDeliveryId=src.ExternalDeliveryId, tgt.ExternalOrderId=src.ExternalOrderId, tgt.RB_Distributor_Discount_Amount__c=src.RB_Distributor_Discount_Amount__c, tgt.OrderAmountGross=src.OrderAmountGross, tgt.OrderAmountDiscount=src.OrderAmountDiscount, tgt.OrderAmountNet=src.OrderAmountNet, tgt.OrderQuantityOrdered=src.OrderQuantityOrdered, tgt.OrderQuantityFree=src.OrderQuantityFree, tgt.OrderQuantityDelivered=src.OrderQuantityDelivered,tgt.InvoiceNumber=src.InvoiceNumber,-- tgt.UserTerritoryId=src.UserTerritoryId,
tgt.DQ=NULL,
tgt.DQR=NULL

  
when not matched then insert (
  SalesOrderId, SalesOrderSrcId, Country, Source, SourceFile, IsDeleted, CreatedDate, 
  LastModifiedDate, ETLDate, OrderDateKey, DeliveryDateKey, ExecAccountId, ExecAccountSrcId, 
  CallId, CallSrcId, WholesalerId, WholesalerSrcId, SalesRepId, SalesRepSrcId, SalesTerritoryId, 
  SalesTerritorySrcId, DeliveryStatus_LOV, DeliveryStatus, OrderType_LOV, OrderType, -- UserTerritoryId,
  Currency, BillingAddressLine1, BillingAddressLine2, BillingCity, BillingCountry, BillingPostalCode, 
  BillingState, ShipAddressLine1, ShipAddressLine2, ShipCity, ShipCountry, ShipPostalCode, ShipState, 
  CustPONumber, ExternalDeliveryId, ExternalOrderId, RB_Distributor_Discount_Amount__c, OrderAmountGross, 
  OrderAmountDiscount, OrderAmountNet, OrderQuantityOrdered, OrderQuantityFree, OrderQuantityDelivered,InvoiceNumber,
DQ,
DQR
)
values (
  src.SalesOrderId, src.SalesOrderSrcId, src.Country, src.Source, src.SourceFile, src.IsDeleted, 
  src.CreatedDate, src.LastModifiedDate, src.ETLDate, src.OrderDateKey, src.DeliveryDateKey,
   src.ExecAccountId, src.ExecAccountSrcId, src.CallId, src.CallSrcId, src.WholesalerId, 
   src.WholesalerSrcId, src.SalesRepId, src.SalesRepSrcId, src.SalesTerritoryId, src.SalesTerritorySrcId, 
   src.DeliveryStatus_LOV, src.DeliveryStatus, src.OrderType_LOV, src.OrderType, src.Currency,--src.UserTerritoryId,
   src.BillingAddressLine1, src.BillingAddressLine2, src.BillingCity, src.BillingCountry, src.BillingPostalCode, 
   src.BillingState, src.ShipAddressLine1, src.ShipAddressLine2, src.ShipCity, src.ShipCountry, src.ShipPostalCode, 
   src.ShipState, src.CustPONumber, src.ExternalDeliveryId, src.ExternalOrderId, 
   src.RB_Distributor_Discount_Amount__c, src.OrderAmountGross, src.OrderAmountDiscount, 
   src.OrderAmountNet, src.OrderQuantityOrdered, src.OrderQuantityFree, src.OrderQuantityDelivered,src.InvoiceNumber, NULL,NULL)