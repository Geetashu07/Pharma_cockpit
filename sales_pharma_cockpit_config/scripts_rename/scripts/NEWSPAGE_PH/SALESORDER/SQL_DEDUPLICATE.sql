CREATE OR REPLACE TEMPORARY VIEW dedup_SALESORDER AS
SELECT * 
  FROM (
         SELECT *
                , row_number() OVER (PARTITION BY (CompanyCode, SOKey, InvoiceKey, VisitKey) ORDER BY SOKey, date_id DESC, date_id_time  DESC) as rn 
           FROM 
                (      
                SELECT   CompanyCode
                         , PartnerCode
                         , POSCode
                         , InvoiceNumber
                         , InvoiceKey
                         , SONumber
                         , CASE
                            WHEN CompanyCode IN ('DE', 'GB', 'CH', 'AT') AND LEFT(SOKey, 2) <> 'SO' THEN 'excluded'
                            ELSE SOKey
                           END AS SOKey
                         , SelloutType
                         , SelloutDate
                         , CurrencyDtl
                         , TotNetInvoiceAmt
                         , VisitKey
                         , UPPER(SalesRepCode) AS SalesRepCode
                         , WarehouseCode
                         , VisitCycleCode
                         , OrderStatus
                         , OrderQuantityDelivered
                         --, GiftReportQty
                         , OrderQuantityOrdered
                         , GrossPrice
                         , PromoDiscount
                         , GiftReportQty AS OrderQuantityFree
                         , NetAmt
                         , TaxAmt
                         , ProductTotal
                         , OrderType
                         , OrderDateKey
                         , ShipToCode
                         , TXT1
                         , TXT2
                         , TXT3
                         , TXT4
                         , TXT5
                         , SalesTerritoryId
                         , SalesTerritorySrcId
                         , BillingAddressLine1
                         , BillingAddressLine2
                         , BillingCity
                         , BillingPostalCode
                         , BillingState
                         , CustPONumber
                         , DeliveryDateKey
                         , DeliverySrcId
                         , OrderSrcId
                         , ExternalDeliveryId
                         , ExternalOrderId
                         , RB_Distributor_Discount_Amount__c
                         , ShipAddressLine1
                         , ShipAddressLine2
                         , ShipCity
                         , ShipCountry
                         , ShipPostalCode
                         , ShipState
                         , WholesalerId
                         , WholesalerSrcId
                         , PaymentTerm
                         , ActualDeliveryValue
                         , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
                         , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
                         , source_filename
                FROM LAND_RB01_SELLOUT_HDR
               )q WHERE q.SOKey <> 'excluded'
        )w
 WHERE rn = 1;

CREATE OR REPLACE TEMPORARY VIEW dedup_SALESORDERITEM_all AS
SELECT * 
  FROM (
         SELECT *
                , row_number() OVER (PARTITION BY (CompanyCode, SOKey, ProductCode, HasFreeGoods) ORDER BY SOKey, date_id DESC, date_id_time  DESC) as rn
           FROM 
                (      
          SELECT CompanyCode
                 , PartnerCode
                 , SONumber
                 , CASE
                     WHEN CompanyCode IN ('DE', 'GB', 'CH', 'AT') AND LEFT(SOKey, 2) <> 'SO' THEN 'excluded'
                     ELSE SOKey
                   END AS SOKey
                 , TotNetInvoiceAmt
                 , ItemStatus
                 --, SoldProductReportQty deleted, will be calculated fully from source
                 , ProductCode
                 --, GiftReportQty
                 , GrossPrice
                 , PromoDiscount
                 , GiftReportQty AS ItemQuantityFree
                 , ItemQuantityDelivered
                 , ItemQuantityOrdered
                 , NetAmt
                 , TaxAmt
                 , ProductTotal
                 , TXT1
                 , TXT2
                 , TXT3
                 , TXT4
                 , TXT5
                 , IsDiscounted
                 , HasFreeGoods
                 , ActualDeliveryValue
                 , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
                 , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
                 , source_filename
          FROM LAND_RB01_SELLOUT_DTL
               )q WHERE q.SOKey <> 'excluded'
        )w
 WHERE rn = 1;

CREATE OR REPLACE TEMPORARY VIEW dedup_SALESORDERITEM_grouped AS
SELECT
  d.CompanyCode,
  d.PartnerCode,
  d.SONumber,
  d.SOKey,
  SUM(d.TotNetInvoiceAmt) AS TotNetInvoiceAmt,
  d.ItemStatus,
  d.ProductCode,
  SUM(d.GrossPrice) AS GrossPrice,
  SUM(d.PromoDiscount) AS PromoDiscount,
  SUM(d.ItemQuantityFree) AS ItemQuantityFree,
  SUM(d.ItemQuantityDelivered) AS ItemQuantityDelivered,
  SUM(d.ItemQuantityOrdered) AS ItemQuantityOrdered,
  SUM(d.NetAmt) AS NetAmt,
  SUM(d.TaxAmt) AS TaxAmt,
  SUM(d.ProductTotal) AS ProductTotal,
  d.TXT1,
  d.TXT2,
  d.TXT3,
  d.TXT4,
  d.TXT5,
  SUM(d.ActualDeliveryValue) AS ActualDeliveryValue,
  d.date_id,
  d.date_id_time,
  d.source_filename
FROM dedup_SALESORDERITEM_all d
GROUP BY
  d.CompanyCode,
  d.PartnerCode,
  d.SONumber,
  d.SOKey,
  d.ItemStatus,
  d.ProductCode,
  d.TXT1,
  d.TXT2,
  d.TXT3,
  d.TXT4,
  d.TXT5,
  d.date_id,
  d.date_id_time,
  d.source_filename;

CREATE OR REPLACE TEMPORARY VIEW dedup_SALESORDERITEM AS
SELECT
  d.CompanyCode,
  d.PartnerCode,
  d.SONumber,
  d.SOKey,
  d.TotNetInvoiceAmt,
  d.ItemStatus,
  d.ProductCode,
  d.GrossPrice,
  d.PromoDiscount,
  d.ItemQuantityFree,
  d.ItemQuantityDelivered,
  d.ItemQuantityOrdered,
  d.NetAmt,
  d.TaxAmt,
  d.ProductTotal,
  d.TXT1,
  d.TXT2,
  d.TXT3,
  d.TXT4,
  d.TXT5,
  d.ActualDeliveryValue,
  d_free_goods.HasFreeGoods,
  d_IsDiscounted.IsDiscounted,
  d.date_id,
  d.date_id_time,
  d.source_filename
FROM dedup_SALESORDERITEM_grouped d
LEFT JOIN (SELECT *, ROW_NUMBER() OVER (PARTITION BY (CompanyCode, SOKey, ProductCode) ORDER BY HasFreeGoods DESC) f_rn FROM dedup_SALESORDERITEM_all) d_free_goods ON d.SOKey = d_free_goods.SOKey AND d.ProductCode = d_free_goods.ProductCode AND d.CompanyCode = d_free_goods.CompanyCode AND d_free_goods.f_rn = 1
LEFT JOIN (SELECT *, ROW_NUMBER() OVER (PARTITION BY (CompanyCode, SOKey, ProductCode) ORDER BY IsDiscounted DESC) d_rn FROM dedup_SALESORDERITEM_all 
) d_IsDiscounted ON d.SOKey = d_IsDiscounted.SOKey AND d.ProductCode = d_IsDiscounted.ProductCode AND d.CompanyCode = d_IsDiscounted.CompanyCode AND d_IsDiscounted.d_rn = 1;