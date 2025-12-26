create or replace temporary view staging_ORDER_HDR AS 
select CONCAT('Newspage_PH_', so.SOKey) AS SalesOrderId
       , so.SOKey AS SalesOrderSrcId
       , SUBSTRING(so.SONumber, 0, INSTR(so.SONumber, '_') - 1) AS SalesOrderHeaderId
       , CONCAT('Newspage_PH_', so.CompanyCode, '_', so.VisitKey) AS CallId
       , so.VisitKey AS CallSrcId
       
       , CONCAT('Newspage_PH', '_', so.CompanyCode, '_', so.POSCode) AS ExecAccountId 
       , so.POSCode AS ExecAccountSrcId 
       
       , CONCAT('Newspage_PH_', so.CompanyCode, '_', so.SalesRepCode) AS SalesRepId
       , so.SalesRepCode AS SalesRepSrcId       
       , CONCAT('Newspage_PH_', so.CompanyCode, '_', COALESCE(geo.NodeId, so.SalesRepCode)) AS SalesTerritoryId -- we'll take it from another file??    we will use salesrep hierarchy potentially, unifing territory and salesrep hierarchy (ILKER call 14-03-2023) so using salesreps as territories
       , COALESCE(geo.NodeId, so.SalesRepCode) AS SalesTerritorySrcId-- we'll take it from another file??  we will use salesrep hierarchy potentially, unifing territory and salesrep hierarchy (ILKER call 14-03-2023) so using salesreps as territories
       
       , so.InvoiceNumber AS InvoiceNumber
       , so.CompanyCode AS Country
       , 'Newspage_PH' AS Source
       , so.BillingAddressLine1 AS BillingAddressLine1
       , so.BillingAddressLine2 AS BillingAddressLine2
       , so.BillingCity AS BillingCity
       , so.CompanyCode as BillingCountry
       , so.BillingPostalCode AS BillingPostalCode
       , so.BillingState AS BillingState
       
       , NULL AS CreatedDate --not important for now
       , so.CurrencyDtl AS Currency --it has (euro) sign here, but probably its not applicable.  we have dimension table with currency, so we could take valeus from there
       , so.CustPONumber AS CustPONumber --for payments that we make, po number for customer if receiving the invoice, not possible in pharmacy
       , date_format(so.SelloutDate, 'yyyyMMdd') AS DeliveryDateKey --ilker to ask  (ILKER call 14-03-2023) whats the selloutdate and orderdatekey?
       
       , NULL AS DeliveryStatus --still in motion, what is orderstatus? (deliverystatus)
       , so.Orderstatus AS DeliveryStatus_LOV --still in motion, what is orderstatus? (deliverystatus)
       
       , so.DeliverySrcId AS DeliverySrcId ---- need to check again
       , so.OrderSrcId AS OrderSrcId --ilker to ask  (ILKER call 14-03-2023)
       , so.ExternalDeliveryId AS ExternalDeliveryId --same as DeliverySrcId
       , so.ExternalOrderId AS ExternalOrderId -- same as OrderSrcId
       
       , so.PromoDiscount AS OrderAmountDiscount
       , so.GrossPrice AS OrderAmountGross
       , so.NetAmt AS OrderAmountNet
       , date_format(so.OrderDateKey, 'yyyyMMdd') AS OrderDateKey
       , so.OrderQuantityFree
       , so.OrderQuantityDelivered -- missing (ILKER call 15-03-2023)
       , so.OrderQuantityOrdered
       
       , NULL AS OrderStatus --still in motion, what is orderstatus? (deliverystatus)
       , so.OrderStatus AS OrderStatus_LOV --still in motion, what is orderstatus? (deliverystatus)
       
       , NULL AS OrderType -- (it can be mapped in the app)
       , so.OrderType AS OrderType_LOV
       
       , so.RB_Distributor_Discount_Amount__c AS RB_Distributor_Discount_Amount__c -- probably can not be specified
       , so.ShipAddressLine1 AS ShipAddressLine1  -- missing (ILKER call 15-03-2023)
       , so.ShipAddressLine2 AS ShipAddressLine2  -- missing (ILKER call 15-03-2023)
       , so.ShipCity AS ShipCity  -- missing (ILKER call 15-03-2023)
       , so.ShipCountry AS ShipCountry --same as companycode ???  -- missing (ILKER call 15-03-2023)
       , so.ShipPostalCode AS ShipPostalCode -- ???  -- missing (ILKER call 15-03-2023)
       , so.ShipState AS ShipState  -- missing (ILKER call 15-03-2023)

       , so.WholesalerId AS WholesalerAccountId
       , concat('Newspage_PH_', so.CompanyCode, '_' , so.PartnerCode) AS WholesalerId -- missing (ILKER call 15-03-2023)
       , so.PartnerCode AS WholesalerSrcId -- missing (ILKER call 15-03-2023)
       , so.PaymentTerm
       , so.ActualDeliveryValue
       , ProductCatalogueDesc
       , PricelistDesc
       
       , current_timestamp() AS ETLDate
       , false AS IsDeleted
       , current_timestamp() AS LastModifiedDate
       , so.source_filename AS SourceFile
       , NULL AS DQ
       , NULL AS DQR
from dedup_SALESORDER so
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON so.CompanyCode = geo.CompanyCode AND so.POSCode = geo.POSCode;

create or replace temporary view staging_ORDER_DTL AS 
select CONCAT('Newspage_PH_', soi.SOKey, '_', soi.ProductCode, '_', COALESCE(soi.HasFreeGoods, '')) AS SalesOrderItemId
       , CONCAT(soi.SOKey, '_', soi.ProductCode, '_', COALESCE(soi.HasFreeGoods, '')) AS SalesOrderItemSrcId
       
       , CONCAT('Newspage_PH_', soi.CompanyCode, '_', soi.ProductCode) AS ExecProductId 
       , soi.ProductCode AS ExecProductSrcId 
       
       , CONCAT('Newspage_PH_', soi.SOKey) AS SalesOrderId
       , soi.SOKey AS SalesOrderSrcId
       
       , soi.CompanyCode AS Country
       , 'Newspage_PH' AS Source
       , NULL AS CreatedDate 
       , so.CurrencyDtl AS Currency
       
       , NULL AS DeliveryStatus --still to be resolved together with delivery status, what should be added here, we have only ItemStatus
       , soi.ItemStatus AS DeliveryStatus_LOV --still to be resolved together with delivery status, what should be added here, we have only ItemStatus
       
       , NULL AS OrderStatus --still to be resolved together with delivery status, what should be added here, we have only ItemStatus
       , soi.ItemStatus AS OrderStatus_LOV --still to be resolved together with delivery status, what should be added here, we have only ItemStatus
       
     
       , soi.IsDiscounted AS IsDiscounted
       , soi.HasFreeGoods AS IsFreeGoods
       , soi.PromoDiscount AS ItemAmountDiscount
       , soi.GrossPrice AS ItemAmountGross
       , soi.NetAmt AS ItemAmountNet
       , soi.ItemQuantityDelivered
       , soi.ItemQuantityFree --need to be resolved, not available in newspage for now
       , soi.ItemQuantityOrdered
       , date_format(so.OrderDateKey, 'yyyyMMdd') AS OrderDateKey
       , NULL AS ProductType
       , NULL AS ProductType_LOV
       , soi.ActualDeliveryValue
       , soi.TXT2 AS ItemDistributorStatusDescription
       , current_timestamp() AS ETLDate
       , false AS IsDeleted
       , current_timestamp() AS LastModifiedDate
       , soi.source_filename AS SourceFile
       , NULL AS DQ
       , NULL AS DQR
 from dedup_SALESORDERITEM soi
INNER JOIN dedup_SALESORDER so
        ON soi.SOKey = so.SOKey;