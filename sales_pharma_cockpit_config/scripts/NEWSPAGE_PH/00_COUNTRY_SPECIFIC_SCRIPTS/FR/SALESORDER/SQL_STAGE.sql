create or replace temporary view staging_ORDER_HDR AS 
select CONCAT('Newspage_PH_', s.SOKey) AS SalesOrderId
       , s.SOKey AS SalesOrderSrcId
       , SUBSTRING(s.SONumber, 0, INSTR(s.SONumber, '_') - 1) AS SalesOrderHeaderId
       , CONCAT('Newspage_PH_', s.CompanyCode, '_', s.VisitKey) AS CallId
       , s.VisitKey AS CallSrcId
       
       , CONCAT('Newspage_PH', '_', s.CompanyCode, '_', s.POSCode) AS ExecAccountId 
       , s.POSCode AS ExecAccountSrcId 
      
       , CONCAT('Newspage_PH_', s.CompanyCode, '_', s.SalesRepCode) AS SalesRepId
       , s.SalesRepCode AS SalesRepSrcId
       
      --  , CONCAT('Newspage_PH_', s.CompanyCode, '_', s.SalesRepCode) AS SalesTerritoryId -- we'll take it from another file??    we will use salesrep hierarchy potentially, unifing territory and salesrep hierarchy (ILKER call 14-03-2023) so using salesreps as territories
      --  , s.SalesRepCode AS SalesTerritorySrcId-- we'll take it from another file??  we will use salesrep hierarchy potentially, unifing territory and salesrep hierarchy (ILKER call 14-03-2023) so using salesreps as territories
       
       , ath.SalesTerritoryId
       , ath.SalesTerritorySrcId

       , s.InvoiceNumber AS InvoiceNumber
       , s.CompanyCode AS Country
       , 'Newspage_PH' AS Source
       , s.BillingAddressLine1 AS BillingAddressLine1
       , s.BillingAddressLine2 AS BillingAddressLine2
       , s.BillingCity AS BillingCity
       , s.CompanyCode as BillingCountry
       , s.BillingPostalCode AS BillingPostalCode
       , s.BillingState AS BillingState
       
       , NULL AS CreatedDate --not important for now
       , s.CurrencyDtl AS Currency --it has (euro) sign here, but probably its not applicable.  we have dimension table with currency, so we could take valeus from there
       , s.CustPONumber AS CustPONumber --for payments that we make, po number for customer if receiving the invoice, not possible in pharmacy
       , date_format(s.SelloutDate, 'yyyyMMdd') AS DeliveryDateKey --ilker to ask  (ILKER call 14-03-2023) whats the selloutdate and orderdatekey?
       
       , NULL AS DeliveryStatus --still in motion, what is orderstatus? (deliverystatus)
       , s.Orderstatus AS DeliveryStatus_LOV --still in motion, what is orderstatus? (deliverystatus)
       
       , s.DeliverySrcId AS DeliverySrcId ---- need to check again
       , s.OrderSrcId AS OrderSrcId --ilker to ask  (ILKER call 14-03-2023)
       , s.ExternalDeliveryId AS ExternalDeliveryId --same as DeliverySrcId
       , s.ExternalOrderId AS ExternalOrderId -- same as OrderSrcId
       
       , s.PromoDiscount AS OrderAmountDiscount
       , s.GrossPrice AS OrderAmountGross
       , s.NetAmt AS OrderAmountNet
       , date_format(s.OrderDateKey, 'yyyyMMdd') AS OrderDateKey
       , s.OrderQuantityFree
       , s.OrderQuantityDelivered -- missing (ILKER call 15-03-2023)
       , s.OrderQuantityOrdered
       
       , NULL AS OrderStatus --still in motion, what is orderstatus? (deliverystatus)
       , s.OrderStatus AS OrderStatus_LOV --still in motion, what is orderstatus? (deliverystatus)
       
       , NULL AS OrderType -- (it can be mapped in the app)
       , s.OrderType AS OrderType_LOV
       
       , s.RB_Distributor_Discount_Amount__c AS RB_Distributor_Discount_Amount__c -- probably can not be specified
       , s.ShipAddressLine1 AS ShipAddressLine1  -- missing (ILKER call 15-03-2023)
       , s.ShipAddressLine2 AS ShipAddressLine2  -- missing (ILKER call 15-03-2023)
       , s.ShipCity AS ShipCity  -- missing (ILKER call 15-03-2023)
       , s.ShipCountry AS ShipCountry --same as companycode ???  -- missing (ILKER call 15-03-2023)
       , s.ShipPostalCode AS ShipPostalCode -- ???  -- missing (ILKER call 15-03-2023)
       , s.ShipState AS ShipState  -- missing (ILKER call 15-03-2023)

       , s.WholesalerId AS WholesalerAccountId
       , concat('Newspage_PH_', s.CompanyCode, '_' , s.PartnerCode) AS WholesalerId -- missing (ILKER call 15-03-2023)
       , s.PartnerCode AS WholesalerSrcId -- missing (ILKER call 15-03-2023)
       , s.PaymentTerm
       , s.ActualDeliveryValue
       , s.ProductCatalogueDesc
       , s.PricelistDesc
       
       , current_timestamp() AS ETLDate
       , false AS IsDeleted
       , current_timestamp() AS LastModifiedDate
       , s.source_filename AS SourceFile
       , NULL AS DQ
       , NULL AS DQR
from dedup_SALESORDER s
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2 ath ON ath.ExecAccountId = CONCAT('Newspage_PH', '_', s.CompanyCode, '_', s.POSCode) AND date_format(s.OrderDateKey, 'yyyyMMdd') BETWEEN ath.StartDate AND ath.EndDate;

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