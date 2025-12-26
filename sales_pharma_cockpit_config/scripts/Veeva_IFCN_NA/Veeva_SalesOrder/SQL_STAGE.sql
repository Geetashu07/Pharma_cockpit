create or replace temporary view staging_veeva_salesorder as    
select
  concat("Veeva_IFCN_NA_",c.Country,"_",SalesOrderSrcId) as SalesOrderId,
  SalesOrderSrcId as SalesOrderSrcId,
  c.Country as Country,
  cast('Veeva_IFCN_NA' as STRING) as Source,
  SourceFile as SourceFile,
  IsDeleted as IsDeleted,
  CreatedDate as CreatedDate,
  LastModifiedDate as LastModifiedDate,
  current_timestamp() as ETLDate,
  date_format(cast(OrderDate as TIMESTAMP), 'yyyyMMdd') as OrderDateKey,
  date_format(cast(DeliveryDate as TIMESTAMP), 'yyyyMMdd') as DeliveryDateKey,
  concat("Veeva_IFCN_NA_",c.Country,"_",ExecAccountSrcId) as ExecAccountId,
  ExecAccountSrcId as ExecAccountSrcId,
  concat("Veeva_IFCN_NA_",c.Country,"_",CallSrcId) as CallId,
  CallSrcId as CallSrcId,
  concat("Veeva_IFCN_NA_",c.Country,"_",WholesalerSrcId) as WholesalerId,
  WholesalerSrcId as WholesalerSrcId,
  concat("Veeva_IFCN_NA_",c.Country,"_",SalesRepSrcId) as SalesRepId,
  SalesRepSrcId as SalesRepSrcId,
--    SalesTerritoryId as SalesTerritoryId,
--     t1.SalesTerritorySrcId as SalesTerritorySrcId,
--     t1.UserTerritoryId as UserTerritoryId,
  Status as OrderStatus_LOV,
  null as OrderStatus,
  Status as DeliveryStatus_LOV,
  null as DeliveryStatus,
--     r.OrderType as OrderType_LOV,
--     null as OrderType,
  Currency as Currency,
  BillingAddressLine1 as BillingAddressLine1,
  BillingAddressLine2 as BillingAddressLine2,
  BillingCity as BillingCity,
  BillingCountry as BillingCountry,
  BillingPostalCode as BillingPostalCode,
  BillingState as BillingState,
  ShipAddressLine1 as ShipAddressLine1,
  ShipAddressLine2 as ShipAddressLine2,
  ShipCity as ShipCity,
  ShipCountry as ShipCountry,
  ShipPostalCode as ShipPostalCode,
  ShipState as ShipState,
  null as CustPONumber,
  null as ExternalDeliveryId,
  RB_Distributor_Order_Number__c as ExternalOrderId,
  cast(RB_Distributor_Discount_Amount__c as decimal(38,2)) as RB_Distributor_Discount_Amount__c,
  cast(ListAmount as decimal(38,2)) as OrderAmountGross,
  cast(TotalDiscount as decimal(38,2)) as OrderAmountDiscount,
  cast(NetAmount as decimal(38,2)) as OrderAmountNet,
  cast(OrderTotalQuantity as decimal(38,2)) as OrderQuantityOrdered,
  null as OrderQuantityFree,
  null as OrderQuantityDelivered,
  RecordTypeId
FROM dedup_veeva_salesorder a join ( 

Select * From
(Select  AccountSrcId, Source, Country,row_number() OVER (PARTITION BY (AccountSrcId) ORDER BY ETLDate DESC) as ROWNUM 
from $environment.sales_pharma_cockpit_gold.mart_Address)  
Where ROWNUM = 1) 

as c
on a.ExecAccountSrcId =  c.AccountSrcId
 Where c.Source = 'Veeva_IFCN_NA' and  c.Country in $countries

;