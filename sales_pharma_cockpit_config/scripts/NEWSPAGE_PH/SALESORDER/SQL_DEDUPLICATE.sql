CREATE
OR REPLACE TEMPORARY VIEW dedup_SALESORDER AS
SELECT
    *
FROM
    (
        SELECT
            *,
            row_number() OVER (
                PARTITION BY (CompanyCode, SOKey, InvoiceKey, VisitKey)
                ORDER BY
                    SOKey,
                    date_id DESC,
                    date_id_time DESC
            ) as rn
        FROM
            (
                SELECT
                    CompanyCode,
                    PartnerCode,
                    POSCode,
                    InvoiceNumber,
                    InvoiceKey,
                    SONumber,
                    CASE
                        WHEN CompanyCode IN ('DE', 'GB', 'CH', 'AT')
                        AND SOKey RLIKE '^[0-9]' THEN 'excluded'
                        ELSE SOKey
                    END AS SOKey,
                    SelloutType,
                    SelloutDate,
                    CurrencyDtl,
                    TotNetInvoiceAmt,
                    VisitKey,
                    UPPER(SalesRepCode) AS SalesRepCode,
                    WarehouseCode,
                    VisitCycleCode,
                    OrderStatus,
                    OrderQuantityDelivered --, GiftReportQty
,
                    OrderQuantityOrdered,
                    GrossPrice,
                    PromoDiscount,
                    GiftReportQty AS OrderQuantityFree,
                    NetAmt,
                    TaxAmt,
                    ProductTotal,
                    OrderType,
                    OrderDateKey,
                    ShipToCode,
                    TXT1,
                    TXT2,
                    TXT3,
                    TXT4,
                    TXT5,
                    SalesTerritoryId,
                    SalesTerritorySrcId,
                    BillingAddressLine1,
                    BillingAddressLine2,
                    BillingCity,
                    BillingPostalCode,
                    BillingState,
                    CustPONumber,
                    DeliveryDateKey,
                    DeliverySrcId,
                    OrderSrcId,
                    ExternalDeliveryId,
                    ExternalOrderId,
                    RB_Distributor_Discount_Amount__c,
                    ShipAddressLine1,
                    ShipAddressLine2,
                    ShipCity,
                    ShipCountry,
                    ShipPostalCode,
                    ShipState,
                    WholesalerId,
                    WholesalerSrcId,
                    PaymentTerm,
                    ActualDeliveryValue,
                    ProductCatalogueDesc,
                    PricelistDesc,
                    SUBSTRING(
                        Source_Filename,
                        INSTR(Source_Filename, 'date_id=') + 8,
                        8
                    ) AS date_id,
                    RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
                    source_filename
                FROM
                    LAND_RB01_SELLOUT_HDR
            ) q
        WHERE
            q.SOKey <> 'excluded'
    ) w
WHERE
    rn = 1;

CREATE
OR REPLACE TEMPORARY VIEW dedup_SALESORDERITEM AS
SELECT
    *
FROM
    (
        SELECT
            *,
            row_number() OVER (
                PARTITION BY (CompanyCode, SOKey, ProductCode, HasFreeGoods)
                ORDER BY
                    SOKey,
                    date_id DESC,
                    date_id_time DESC
            ) as rn
        FROM
            (
                SELECT
                    CompanyCode,
                    PartnerCode,
                    SONumber,
                    CASE
                        WHEN CompanyCode IN ('DE', 'GB', 'CH', 'AT')
                        AND SOKey RLIKE '^[0-9]' THEN 'excluded'
                        ELSE SOKey
                    END AS SOKey,
                    TotNetInvoiceAmt,
                    ItemStatus --, SoldProductReportQty deleted, will be calculated fully from source
,
                    ProductCode --, GiftReportQty
,
                    GrossPrice,
                    PromoDiscount,
                    GiftReportQty AS ItemQuantityFree,
                    ItemQuantityDelivered,
                    ItemQuantityOrdered,
                    NetAmt,
                    TaxAmt,
                    ProductTotal,
                    TXT1,
                    TXT2,
                    TXT3,
                    TXT4,
                    TXT5,
                    IsDiscounted,
                    HasFreeGoods,
                    ActualDeliveryValue,
                    SUBSTRING(
                        Source_Filename,
                        INSTR(Source_Filename, 'date_id=') + 8,
                        8
                    ) AS date_id,
                    RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
                    source_filename
                FROM
                    LAND_RB01_SELLOUT_DTL
            ) q
        WHERE
            q.SOKey <> 'excluded'
    ) w
WHERE
    rn = 1;