# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.config import Catalog
from pharmacy.utils import create_view, get_view_definition

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

SALES_CATALOG = f"{Catalog.sales_catalog.name}"

# COMMAND ----------

# MAGIC %md
# MAGIC # PHARMACY - FACTS

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_fact_call_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_fact_call_t"
columns_definition = """
  callid
  COMMENT 'Primary Key for the Call, which is a composite key consisting of a code for the source + CallSrcId',
  CallIdNumHash,
  country
  COMMENT '2 Digit ISO Country Code',
  Source
  COMMENT 'Source System from which the record was acquired',
  calldatekey
  COMMENT 'The date in foreign key format YYYYMMDD, which relates to the dates table ',
  callDate,
  SalesRepId
  COMMENT 'Foreign key to the SalesRep Table, usually best to use UserTerritoryId relationship instead',
  SalesRepIdNumHash,
  salesrep_datekey
  COMMENT 'Concatenation of SalesRepIdNumHash and CallDateKey',
  callstatus
  COMMENT 'Global list of call statuses such as Planned, In Progress, Completed',
  callstatus_LOV
  COMMENT 'Local list of call statuses that need to be mapped to the global values',
  cycleid
  COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  eventtype
  COMMENT 'Global list of event types such as Appointment, Call',
  eventtype_LOV
  COMMENT 'Local list of event types that should be mapped to the global values',
  callduration,
  calltype
  COMMENT 'Global list of call types such as Individual',
  calltype_LOV
  COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV',
  salesterritoryid
  COMMENT 'Foreign key to the SalesTerritory Table, usually best to use UserTerritoryId relationship instead',
  SalesTerritoryIdNumHash,
  accountid,
  accountidNumHash,
  execaccountid
  COMMENT 'Key to ExecAccount',
  ExecAccountIdNumHash,
  ExecAccountId_calldatekey,
  ExecAccountIdNumHash_calldatekey,
  AccountExternalId14NumHash,
  AccountExternalId14NumHash_calldatekey,
  isdetailed,
  detailingtotalduration,
  order_count,
  VisitIsVisionStore,
  PartitionCode
  COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_fact_call_t contains data related to sales calls made by representatives. It includes information such as call status, duration, type, and date. The table also references other tables for sales representative and territory details. Each call is uniquely identified by a composite key and associated with a specific country and source system. The data in this table is crucial for tracking sales activities, analyzing call performance, and monitoring customer interactions.'
"""
view_definition = f"""
WITH duration_calls AS (
    SELECT
        callid,
        sum(duration) AS duration
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_keymessages
    GROUP BY
        callid
),
call_cycle AS (
    SELECT
        cy.cycleid,
        c.callid -- , max(cy.datecreated)
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_call as c
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_dates as da on c.calldatekey = da.datekey
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy on da.Date between cy.StartDate
        and cy.EndDate
        and IF(cy.Source = 'Newspage_PH' and c.Source = 'Cegedim 46 File', 'Newspage_PH', c.Source) = cy.Source
        and cy.country = c.country
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s ON c.SalesRepId = s.SalesRepId
        AND s.islatest
        AND s.RouteType = cy.RouteType
    where
        cy.Channel in ('Pharmacy', 'Both')
    group by
        c.callid,
        cy.cycleid
),
orders AS (
    SELECT
        callid,
        count(salesorderid) as order_count
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesorder
    where
        orderamountnet > 5
    GROUP BY
        callid
),
visionScore AS (
    SELECT
        v.callid,
        SUM(v.VisionScore) VisionScore
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_visionstoreaudit v
    where
        v.auditdatekey >= year(current_date()) -5 || '0101'
        and v.isDeleted = False
    GROUP BY
        v.callid
)
SELECT
    DISTINCT c.callid,
    xxhash64(c.callid) as CallIdNumHash,
    c.country,
    c.Source,
    c.calldatekey,
    TO_TIMESTAMP(string(c.calldatekey), 'yyyyMMdd') AS callDate,
    COALESCE(rs.RelatedSalesRepId, c.salesrepid) AS SalesRepId,
    --knitting change
    xxhash64(COALESCE(rs.RelatedSalesRepId, c.salesrepid)) as SalesRepIdNumHash,
    xxhash64(COALESCE(rs.RelatedSalesRepId, c.salesrepid)) || c.calldatekey AS salesrep_datekey,
    --knitting change
    c.callstatus,
    c.callstatus_LOV,
    cc.cycleid,
    xxhash64(cc.cycleid) as CycleIdNumHash,
    c.eventtype,
    c.eventtype_LOV,
    if(c.callduration < 0, null, c.callduration) as callduration,
    c.calltype,
    c.calltype_LOV,
    c.country || c.calltype_LOV as CountryCodeCallTypeLOV,
    IF(c.Source = 'Newspage_PH', c.salesterritoryid, COALESCE(ut.salesterritoryid, c.salesterritoryid)) AS salesterritoryid,
    --knitting change 
    IF(c.Source = 'Newspage_PH', xxhash64(c.salesterritoryid), xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid))) AS SalesTerritoryIdNumHash,
    -- COALESCE(ut.salesterritoryid, c.salesterritoryid) AS salesterritoryid ,                                             --knitting change 
    -- xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid)) as SalesTerritoryIdNumHash,                --knitting change         
    COALESCE(rc.relatedcustomerid, a.accountid) AS accountid,
    --knitting change 
    xxhash64(COALESCE(rc.relatedcustomerid, a.accountid)) as accountidNumHash,
    --knitting change
    COALESCE(rc.relatedcustomerid, c.execaccountid) AS execaccountid,
    --knitting change 
    xxhash64(COALESCE(rc.relatedcustomerid, c.execaccountid)) as ExecAccountIdNumHash,
    --knitting change 
    c.execaccountid || '_' || c.calldatekey as ExecAccountId_calldatekey,
    xxhash64(c.execaccountid || '_' || c.calldatekey) as ExecAccountIdNumHash_calldatekey,
    xxhash64(a.ExternalId14) as AccountExternalId14NumHash,
    xxhash64(a.ExternalId14 || '_' || c.calldatekey) as AccountExternalId14NumHash_calldatekey,
    IF(c.detailedproducts IS NOT NULL, 1, 0) AS isdetailed,
    cast(ky.duration AS int) AS detailingtotalduration,
    orders.order_count,
    IF(c.country = 'GR' AND vs.VisionScore >= 70, 1, 0) AS VisitIsVisionStore,
    COALESCE(rp.newPartition, c.PartitionCode) AS PartitionCode,
    --knitting change
    c.IsON_QA_PBI,
    c.IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_call AS c
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 AS a ON c.execaccountid = a.execaccountid
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON a.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON a.accountid = rc.customerid
    and a.source != 'Veeva' --04-21- strange situation, veeva has accountid different in call and account (same row in pbi.fact_call_t) so knitting wouldnt happen for veeva
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON c.SalesRepId = rs.salesrepid
    and c.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
    LEFT JOIN orders ON orders.callid = c.callid
    LEFT JOIN call_cycle as cc ON c.callid = cc.callid
    LEFT JOIN duration_calls AS ky ON ky.callid = c.callid
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s ON c.SalesRepId = s.SalesRepId
    LEFT JOIN visionScore vs ON c.callid = vs.callid
WHERE
    s.IsLatest = 'true'
    AND a.IsLatest = 'true'
    AND c.calldatekey >= year(current_date()) -5 || '0101'
    AND c.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
    AND c.isDeleted = False
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_cycle_targets

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_cycle_targets"
columns_definition = """
CycleId,
CycleSrcId,
CycleIdNumHash,
AccountId,
AccountIdNumHash,
SalesTeamName,
AssType,
AssCd,
TargetType,
TargetValue,
Country,
Source,
PartitionCode,
IsAppGenerated
"""
view_comment = """
"""
view_definition = f"""
WITH mappings AS (
  SELECT DISTINCT
    Classification,
    Classification_LOV,
    Country,
    Source
  FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
)
SELECT
  ctf.CycleId,
  ctf.CycleSrcId,
  xxhash64(ctf.CycleId) AS CycleIdNumHash,
  a.AccountId,
  xxhash64(a.AccountId) AS AccountIdNumHash,
  ctf.SalesTeamName,
  ctf.AssType,
  IF(
    ctf.AssType == 'Segmentation', IFNULL(mappings.Classification, ctf.AssCd), ctf.AssCd
  ) AS AssCd,
  ctf.TargetType,
  ctf.TargetValue,
  ctf.Country,
  ctf.Source,
  ctf.PartitionCode,
  IF(ctf.SourceFile == 'App Generated', True, False) AS IsAppGenerated
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycleplantargetfrequency AS ctf
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 AS a
      ON a.IsLatest = True
      AND ctf.AssCd = a.AccountSrcId
      AND ctf.Source = a.Source
      AND ctf.Country = a.Country
    LEFT JOIN mappings
      ON mappings.Classification_LOV = ctf.AssCd
      AND mappings.Country = ctf.Country
      AND mappings.Source = ctf.Source
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_salesorderitem_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_salesorderitem_t"
columns_definition = """
  salesrepid
  COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
  SalesRepIdNumHash,
  accountid,
  accountidNumHash,
  ExecAccountId
  COMMENT 'Foreign Key to Account Table',
  ExecAccountIdNumHash,
  AccountExternalId14NumHash,
  OrderDateKey
  COMMENT 'Foreign Key to Dates Table based on date order was taken',
  OrderDate,
  DeliveryDateKey
  COMMENT 'Foreign key to Dates Table',
  OrderType
  COMMENT 'Order Type',
  OrderType_LOV
  COMMENT 'Order Type',
  SalesTerritoryId
  COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
  SalesTerritoryIdNumHash,
  WholesalerId
  COMMENT 'Unique Id of Record',
  WholesalerIdNumHash,
  CycleId
  COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  Country
  COMMENT '2 Digit ISO Country Code',
  Source
  COMMENT 'Source System from which the record was acquired',
  SalesOrderId
  COMMENT 'Unique Id to record',
  SalesOrderIdNumHash,
  SalesOrderItemId
  COMMENT 'Unique Id to record',
  SalesOrderItemIdNumHash,
  SalesOrderHeaderId,
  Source_Country_OrderSrcIdNumHash,
  ExecProductId
  COMMENT 'Foreign key for ExecProduct Table',
  ExecProductIdNumHash,
  ExecProductChildId,
  ExecProductChildIdNumHash,
  DeliveryStatus_LOV
  COMMENT 'Local Delivery Status',
  DeliveryStatus
  COMMENT 'Global Delivery Status',
  OrderStatus_LOV,
  OrderStatus,
  ItemStatus_LOV
  COMMENT 'Local Delivery Status',
  ItemStatus
  COMMENT 'Global Delivery Status',
  Currency
  COMMENT 'Currency of the order',
  DeliverySrcId
  COMMENT 'Key for Data Supplier',
  DeliverySrcIdNumHash,
  OrderSrcId
  COMMENT 'Key for Data Supplier',
  ExternalDeliveryId
  COMMENT 'Key for External Data Supplier',
  ExternalOrderId
  COMMENT 'Key for External Data Supplier',
  CallType
  COMMENT 'Global list of call types such as Individual',
  CallType_LOV
  COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV',
  ItemAmountGross
  COMMENT 'SKU Level Gross Sales',
  ItemAmountDiscount
  COMMENT 'SKU Level Discount',
  ItemAmountNet
  COMMENT 'SKU Level Net Sales (Gross - Discount)',
  ItemQuantityOrdered
  COMMENT 'SKU Quantity Ordered',
  ItemQuantityDelivered
  COMMENT 'SKU Quantity Delivered',
  ItemQuantityFree
  COMMENT 'SKU Quantity Free',
  ItemQuantityOrdered_Child,
  ItemQuantityDelivered_Child,
  ItemQuantityFree_Child,
  Quantity_Child,
  ItemAmountGrossGBP,
  ItemAmountNetGBP,
  ItemAmountDiscountGBP,
  RankForQuantity,
  PaymentTerm,
  ActualDeliveryValueOrder,
  ActualDeliveryValueItem,
  ProductCatalogue,
  Pricelist,
  WholesalerAccountId,
  ItemDistributorStatus,
  PartitionCode
  COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI
  COMMENT 'Does row is pushed to QA model',
  IsON_PROD_PBI
  COMMENT 'Does row is pushed to PROD model'
"""
view_comment = """
  COMMENT 'The table pbi_views_salesorderitem_t contains data related to sales orders, including information on sales representatives, accounts, order dates, order types, territories, wholesalers, cycles, countries, and data sources. It serves as a central repository for tracking sales transactions and analyzing sales performance within the business. The table links to other tables such as SalesRep, Account, Dates, and SalesTerritory to provide a comprehensive view of the sales process. Data in this table is crucial for monitoring sales activities, identifying trends, and making informed business decisions.'
"""
view_definition = f"""
WITH call_cycle AS (
    SELECT
        cy.cycleid,
        c.SalesOrderId -- , max(cy.datecreated)
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesorder as c
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_dates as da on c.OrderDateKey = da.datekey
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy on da.Date between cy.StartDate
        and cy.EndDate
        and case
            when (
                cy.Source = 'Newspage_PH'
                and c.Source = 'Cegedim 46 File'
            ) then 'Newspage_PH'
            else c.Source
        end = cy.source
        and cy.country = c.country
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s ON c.SalesRepId = s.SalesRepId
        AND s.islatest
        AND s.RouteType = cy.RouteType
    where
        cy.Channel in ('Pharmacy', 'Both')
    group by
        c.SalesOrderId,
        cy.cycleid
)
select
    COALESCE(rs.RelatedSalesRepId, o.salesrepid) AS salesrepid --knitting
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, o.salesrepid)) as SalesRepIdNumHash --knitting
,
    COALESCE(rc.relatedcustomerid, a.accountid) AS accountid --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, a.accountid)) as accountidNumHash --knitting
,
    COALESCE(rc.relatedcustomerid, o.execaccountid) AS execaccountid --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, o.execaccountid)) as ExecAccountIdNumHash --knitting
,
    xxhash64(a.ExternalId14) as AccountExternalId14NumHash,
    o.OrderDateKey,
    TO_TIMESTAMP(string(o.OrderDateKey), 'yyyyMMdd') AS OrderDate,
    o.DeliveryDateKey,
    o.OrderType,
    o.OrderType_LOV,
CASE
        WHEN o.Source = 'Newspage_PH' THEN o.salesterritoryid
        WHEN o.Source = 'Universal'
        AND o.Country = 'DE' THEN o.salesterritoryid
        ELSE COALESCE(ut.salesterritoryid, o.salesterritoryid)
    END AS salesterritoryid --knitting change 
,
CASE
        WHEN o.Source = 'Newspage_PH' THEN xxhash64(o.salesterritoryid)
        WHEN o.Source = 'Universal'
        AND o.Country = 'DE' THEN xxhash64(o.salesterritoryid)
        ELSE xxhash64(
            COALESCE(ut.salesterritoryid, o.salesterritoryid)
        )
    END AS SalesTerritoryIdNumHash -- , COALESCE(ut.salesterritoryid, o.salesterritoryid) AS salesterritoryid                                             --knitting change 
    -- , xxhash64(COALESCE(ut.salesterritoryid, o.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
,
    o.WholesalerId,
    xxhash64(o.WholesalerId) as WholesalerIdNumHash,
    cc.CycleId,
    xxhash64(cc.cycleid) as CycleIdNumHash,
    o.Country,
    o.Source,
    i.SalesOrderId,
    xxhash64(i.SalesOrderId) as SalesOrderIdNumHash,
    i.SalesOrderItemId,
    xxhash64(i.SalesOrderItemId) as SalesOrderItemIdNumHash,
    o.SalesOrderHeaderId,
    xxhash64(
        concat(o.Source, "_", o.Country, "_", o.OrderSrcId)
    ) AS Source_Country_OrderSrcIdNumHash,
    COALESCE(erp.relatedproductid, i.ExecProductId) AS ExecProductId --knitting
,
    xxhash64(COALESCE(erp.relatedproductid, i.ExecProductId)) as ExecProductIdNumHash --knitting
,
    COALESCE(
        erpc.relatedproductid,
        pc.ExecProductId,
        erp.relatedproductid,
        i.ExecProductId
    ) AS ExecProductChildId --knitting
,
    xxhash64(
        COALESCE(
            erpc.relatedproductid,
            pc.ExecProductId,
            erp.relatedproductid,
            i.ExecProductId
        )
    ) AS ExecProductChildIdNumHash,
    o.DeliveryStatus_LOV as DeliveryStatus_LOV,
    o.DeliveryStatus as DeliveryStatus,
    IF(o.Source IN('Universal', 'Newspage_PH'), o.OrderStatus_LOV, i.OrderStatus_LOV) AS OrderStatus_LOV,
    IF(o.Source IN('Universal', 'Newspage_PH'), o.OrderStatus, i.OrderStatus) AS OrderStatus,
    i.DeliveryStatus_LOV as ItemStatus_LOV,
    i.DeliveryStatus as ItemStatus,
    i.Currency,
    o.DeliverySrcId,
    xxhash64(o.DeliverySrcId) AS DeliverySrcIdNumHash,
    o.OrderSrcId,
    o.ExternalDeliveryId,
    o.ExternalOrderId,
    fc.CallType,
    fc.CallType_LOV,
    o.country || fc.calltype_LOV as CountryCodeCallTypeLOV,
    COALESCE(
        round(i.ItemAmountGross * b.AllocPerc / 100.0, 2),
        i.ItemAmountGross
    ) AS ItemAmountGross --i.ItemAmountGross
,
    COALESCE(
        round(i.ItemAmountDiscount * b.AllocPerc / 100.0, 2),
        i.ItemAmountDiscount
    ) AS ItemAmountDiscount --i.ItemAmountDiscount
,
    COALESCE(
        round(i.ItemAmountNet * b.AllocPerc / 100.0, 2),
        i.ItemAmountNet
    ) AS ItemAmountNet --i.ItemAmountNet
,
    i.ItemQuantityOrdered,
    i.ItemQuantityDelivered,
    i.ItemQuantityFree,
    COALESCE(
        i.ItemQuantityOrdered * b.Quantity,
        i.ItemQuantityOrdered
    ) AS ItemQuantityOrdered_Child,
    COALESCE(
        i.ItemQuantityDelivered * b.Quantity,
        i.ItemQuantityDelivered
    ) AS ItemQuantityDelivered_Child,
    COALESCE(
        i.ItemQuantityFree * b.Quantity,
        i.ItemQuantityFree
    ) AS ItemQuantityFree_Child,
    COALESCE(b.Quantity, 1) AS Quantity_Child,
    round(
        COALESCE(
            i.ItemAmountGross * b.AllocPerc / 100.0,
            i.ItemAmountGross
        ) * FiscalYearFullYear,
        2
    ) as ItemAmountGrossGBP,
    round(
        COALESCE(
            i.ItemAmountNet * b.AllocPerc / 100.0,
            i.ItemAmountNet
        ) * FiscalYearFullYear,
        2
    ) as ItemAmountNetGBP,
    round(
        COALESCE(
            i.ItemAmountDiscount * b.AllocPerc / 100.0,
            i.ItemAmountDiscount
        ) * FiscalYearFullYear,
        2
    ) as ItemAmountDiscountGBP,
    row_number() over(
        PARTITION BY i.SalesOrderItemId
        ORDER BY
            i.ExecProductId
    ) as RankForQuantity,
    o.PaymentTerm,
    o.ActualDeliveryValue AS ActualDeliveryValueOrder,
    i.ActualDeliveryValue AS ActualDeliveryValueItem,
    o.ProductCatalogue,
    o.Pricelist,
    o.WholesalerAccountId,
    i.ItemDistributorStatus,
    COALESCE(rp.newPartition, i.PartitionCode) AS PartitionCode,
    -- knitting add,
    i.IsON_QA_PBI,
    i.IsON_PROD_PBI
from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesorderitem as i
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesorder as o on o.salesorderid = i.salesorderid
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = o.ExecAccountId
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON a.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON a.accountid = rc.customerid
    and a.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON o.SalesRepId = rs.salesrepid
    and o.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON i.ExecProductId = erp.productid
    and i.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
    AND NOT (
        o.Source = 'Universal'
        AND o.country = 'DE'
    )
    left join call_cycle as cc on cc.SalesOrderId = o.SalesOrderId
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on o.callid = fc.callid
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_exchangerates on i.Currency = FromCurrencyCode
    and left(o.OrderDateKey, 6) = YearMonth
    and ToCurrencyCode = 'GBP'
    and ExchangeRateCode = 'CPY'
    and ExchangeRateType = 'AVGRATE'
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct p on i.ExecProductId = p.ExecProductId
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_bom b on p.ProductRBCode = b.ProductCode
    and p.PartitionCode = b.PartitionCode
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct pc on b.ChildProductCode = pc.ProductRBCode
    and pc.PartitionCode = b.PartitionCode
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erpc ON pc.ExecProductId = erpc.productid
    and pc.source != 'Veeva'
where
    a.IsLatest = 'true' --and o.OrderDateKey >= year(current_date())-5||'0101'
    and o.isDeleted = False
    and i.isDeleted = False
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_distributionaudit_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_distributionaudit_t"
columns_definition = """
  Country 
  COMMENT 'Country Code Used to Partition Data', 
  Source 
  COMMENT 'Source of Data', 
  DateKey
  COMMENT 'Foreign Key to Dates Table',
  Date,
  Month
  COMMENT 'Assigns the corresponding month abbreviation',
  ExecAccountId 
  COMMENT 'Key to ExecAccount',
  ExecAccountIdNumHash, 
  AccountDateKey_withoutexception
  COMMENT 'Concatenation of ExecAccountIdNumHash and DateKey',
  AccountExternalId14NumHash,
  AccountDateKey_withexception
  COMMENT 'Concatenation of AccountExternalId14NumHash and DateKey',
  ExecProductId
  COMMENT 'Integer Product Id taken from ProductSrcId', 
  ExecProductIdNumHash, 
  SalesRepId
  COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table', SalesRepIdNumHash,
  SalesTerritoryId 
  COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
  SalesTerritoryIdNumHash, 
  CycleId 
  COMMENT 'Integer Call Id taken from CallSrcId', CycleIdNumHash,
  CallType 
  COMMENT 'Global list of call types such as Individual', 
  CallType_LOV
  COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV', 
  IsAudited
  COMMENT 'Was the SKU Audited', 
  InStock 
  COMMENT 'Is the SKU In Stock', 
  IsMSL
  COMMENT 'Is the SKU a Must Stock List Item', 
  MSLInStock
  COMMENT 'SKU is both In Stock and part of Must Stock List', 
  MSLUnitsInStock, 
  Facings,
  LocationName, 
  LocationName_LOV, 
  MSLType, 
  Brand, 
  Segment, 
  HierarchyType, 
  InStockQuantity,
  FacingQuantity, 
  FacingCount, 
  CategoryFacingCount, 
  PartitionCode
  COMMENT 'Partition Code used to partition data in to files', IsON_QA_PBI, IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_distributionaudit_t in the sales_pharma_cockpit_gold schema contains data related to distribution audits in the pharmaceutical sales domain. It includes information on country codes, data sources, dates, executive account IDs, product IDs, sales representative IDs, sales territories, call IDs, call types, audit status, stock availability, and Must Stock List items. This data is crucial for tracking distribution activities, auditing product availability, and monitoring sales performance across different regions and product categories.'
"""
view_definition = f"""
WITH cycle AS 
            ( 
                    SELECT  
                        da.datekey
                        ,cy.cycleid
                        ,cy.country
                        ,cy.source  
                        ,cy.RouteType
                     from { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_dates as da  
                      left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy
                          on da.Date between cy.StartDate and cy.EndDate
                     where cy.Channel in ('Pharmacy', 'Both')
            )
 SELECT 


       d.Country
      ,d.Source
      ,d.ActivityDateKey as DateKey
      ,TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') AS Date
      ,CASE 
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '01' THEN 'a. Jan'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '02' THEN 'b. Feb'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '03' THEN 'c. Mar'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '04' THEN 'd. Apr'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '05' THEN 'e. May'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '06' THEN 'f. Jun'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '07' THEN 'g. Jul'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '08' THEN 'h. Aug'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '09' THEN 'i. Sep'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '10' THEN 'j. Oct'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '11' THEN 'k. Nov'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '12' THEN 'l. Dec'
      END AS Month
    --knitting start
    , COALESCE(rc.relatedcustomerid, d.execaccountid) AS ExecAccountId         
    , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) as ExecAccountIdNumHash
    , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) || d.ActivityDateKey AS AccountDateKey_withoutexception
    , xxhash64(a.ExternalId14) as AccountExternalId14NumHash
    ,xxhash64(a.ExternalId14) || d.ActivityDateKey AS AccountDateKey_withexception
    , COALESCE(erp.relatedproductid, d.ExecProductId) AS ExecProductId
    , xxhash64(COALESCE(erp.relatedproductid, d.ExecProductId)) as ExecProductIdNumHash

    , COALESCE(rs.RelatedSalesRepId, d.SalesRepId) AS SalesRepId
    , xxhash64(COALESCE(rs.RelatedSalesRepId, d.SalesRepId)) as SalesRepIdNumHash
    , IF(d.Source = 'Newspage_PH', d.salesterritoryid, COALESCE(ut.salesterritoryid, d.salesterritoryid)) AS salesterritoryid --knitting change
    , IF(d.Source = 'Newspage_PH', xxhash64(d.salesterritoryid), xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid))) AS SalesTerritoryIdNumHash

    -- , COALESCE(ut.salesterritoryid, d.salesterritoryid) AS salesterritoryid                                             --knitting change 
    -- , xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
    --knitting end
	  
      ,c.CycleId  --because callid is sometimes empty, we can't take this from join with call, so it's taken by joining to cycles and respective cycle for the datekey is taken
      ,xxhash64(c.CycleId) as CycleIdNumHash
      ,fc.CallType
      ,fc.CallType_LOV
      ,d.country || fc.calltype_LOV as CountryCodeCallTypeLOV
      ,d.IsAudited
      ,d.InStock
      ,d.IsMSL
      ,d.MSLInStock
      ,d.MSLUnitsInStock
      ,cast(d.FacingsSimple as int) as Facings
      ,d.LocationName
      ,d.LocationName_LOV
      ,d.MSLType
      ,d.Brand
      ,d.Segment
      ,d.HierarchyType
      ,d.InStockQuantity
      ,d.FacingQuantity
      ,d.FacingCount
      ,d.CategoryFacingCount
      ,COALESCE(rp.newPartition, d.PartitionCode) AS PartitionCode --added knitting
      ,d.IsON_QA_PBI
      ,d.IsON_PROD_PBI
  FROM { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_distributionaudit d
  left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
  left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = d.ExecAccountId
  left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct p
  on d.ExecProductId = p.ExecProductId
  
    LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp       
    ON              d.partitioncode = rp.oldpartition  

    LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
    ON              p.ExecProductId = erp.productid
    and d.source != 'Veeva' 
    
    LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc
    ON              d.execaccountid = rc.customerid
    and d.source != 'Veeva' 
    
    LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs
    ON              d.SalesRepId = rs.salesrepid
    and d.source != 'Veeva' 
    
    LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut 
    ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
  
  left join cycle c
    on d.ActivityDateKey = c.datekey
    and  case when (c.Source = 'Newspage_PH' and d.Source = 'Cegedim 46 File') then 'Newspage_PH' else d.Source end = c.source
    and d.country = c.country 
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s ON d.SalesRepId = s.SalesRepId
    AND s.islatest
    AND s.RouteType = c.RouteType
  
  WHERE d.SalesRepId is not null
   and coalesce(p.isPrimaryDisplay,false) <> true 
   and coalesce(p.isSecondaryDisplay,false) <> true
   and d.ActivityDateKey >= year(current_date())-5||'0101'
   and d.isDeleted = False
   and a.IsLatest = 'true'
  and (d.country <> 'FR' OR (d.country = 'FR' AND d.Source = 'Newspage_PH'))
  union --France Universal and Softserve mix
select 
     d.Country
    ,'Universal' as Source
    ,d.ActivityDateKey as DateKey
    , TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') AS Date
	,CASE 
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '01' THEN 'a. Jan'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '02' THEN 'b. Feb'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '03' THEN 'c. Mar'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '04' THEN 'd. Apr'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '05' THEN 'e. May'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '06' THEN 'f. Jun'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '07' THEN 'g. Jul'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '08' THEN 'h. Aug'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '09' THEN 'i. Sep'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '10' THEN 'j. Oct'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '11' THEN 'k. Nov'
        WHEN SUBSTRING(d.ActivityDateKey, 5, 2) = '12' THEN 'l. Dec'
      END AS Month
    --knitting start
    , COALESCE(rc.relatedcustomerid, d.execaccountid) AS ExecAccountId         
    , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) as ExecAccountIdNumHash
    , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) || d.ActivityDateKey AS AccountDateKey_withoutexception
    , xxhash64(a.ExternalId14) as AccountExternalId14NumHash
    ,xxhash64(a.ExternalId14) || d.ActivityDateKey AS AccountDateKey_withexception
    , COALESCE(erp.relatedproductid, d.ExecProductId) AS ExecProductId
    , xxhash64(COALESCE(erp.relatedproductid, d.ExecProductId)) as ExecProductIdNumHash
    , COALESCE(rs.RelatedSalesRepId, d.SalesRepId) AS SalesRepId
    , xxhash64(COALESCE(rs.RelatedSalesRepId, d.SalesRepId)) as SalesRepIdNumHash

    , COALESCE(ut.salesterritoryid, d.salesterritoryid) AS salesterritoryid                                             --knitting change 
    , xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
    --knitting end
	
	
    ,c.CycleId  --because callid is sometimes empty, we can't take this from join with call, so it's taken by joining to cycles and respective cycle for the datekey is taken
    ,xxhash64(c.CycleId) as CycleIdNumHash
    ,null as CallType
    ,null as CallType_LOV
    ,null as CountryCodeCallTypeLOV
    , 1 as IsAudited
    ,d.InStock
    , ismsl
    ,IF(ismsl = 1 and d.InStock = 1, 1, 0) AS MSLInStock
    ,d.Facings
    ,cast(d.Facings as int) as Facings
    ,null as LocationName
    ,null as LocationName_LOV
    ,null as MSLType
    ,null as Brand
    ,null as Segment
    ,null as HierarchyType
    ,null as InStockQuantity
    ,null as FacingQuantity
    ,null as FacingCount
    ,null as CategoryFacingCount 
    ,COALESCE(rp.newPartition, '07FR') AS PartitionCode
    ,true AS IsON_QA_PBI
    ,true AS IsON_PROD_PBI

from 
{ SALES_CATALOG }.sales_pharma_cockpit_gold.mart_distribution d
left join cycle c
  on d.ActivityDateKey = c.datekey
 and 'Universal' = c.source
  and d.country = c.country
  
  LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp       
  ON              '07FR' = rp.oldpartition  

  LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
  ON              d.ExecProductId = erp.productid
  and d.source != 'Veeva' 
  
  LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc
  ON              d.execaccountid = rc.customerid
  and d.source != 'Veeva' 
  
  LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs
  ON              d.SalesRepId = rs.salesrepid
  and d.source != 'Veeva' 
  
  LEFT JOIN       { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut 
  ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
  LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 as a ON a.execaccountid = d.ExecAccountId
  
Where d.country = 'FR' AND d.source <> 'Newspage_PH'
 and d.ActivityDateKey >= year(current_date())-5||'0101'
 and a.IsLatest = 'true'
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_keymessages_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_keymessages_t"
columns_definition = """
  DateKey
  COMMENT 'The date in foreign key format YYYYMMDD, which relates to the dates table ',
  Date,
  SalesRepId
  COMMENT 'Foreign key to the SalesRep Table, usually best to use UserTerritoryId relationship instead',
  SalesRepIdNumHash,
  CycleId
  COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  SalesterritoryId
  COMMENT 'Foreign key to the SalesTerritory Table, usually best to use UserTerritoryId relationship instead',
  SalesterritoryIdNumHash,
  KeyMessagesId
  COMMENT 'Unique Key for this record',
  KeyMessagesIdNumHash,
  TxnKey,
  AccountId,
  AccountIdNumHash,
  CallType
  COMMENT 'Global list of call types such as Individual',
  CallType_LOV
  COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV',
  ExecAccountId
  COMMENT 'Key to ExecAccount',
  ExecAccountIdNumHash,
  AccountExternalId14NumHash,
  CallId
  COMMENT 'Integer Call Id taken from CallSrcId',
  CallIdNumHash,
  ExecAccountIdNumHash_calldatekey,
  AccountExternalId14NumHash_calldatekey,
  ExecProductId
  COMMENT 'Integer Product Id taken from ProductSrcId',
  ExecProductIdNumHash,
  CallProductDetailing
  COMMENT 'Concatenation of CallIdNumHash and ExecProductIdNumHash',
  PresentationId
  COMMENT 'Foreign Key to Presentation Table',
  PresentationIdNumHash,
  KeyMessage
  COMMENT 'Key Message Delivered to HCP',
  Duration
  COMMENT 'Duration in seconds',
  Source
  COMMENT 'Source of Data',
  Reaction
  COMMENT 'Positive or Negative Reaction to Message',
  Reaction_LOV
  COMMENT 'Positive or Negative Reaction to Message',
  Response1,
  Response2,
  Response3,
  Response4,
  Response5,
  Response6,
  PowerDetailing,
  DetailingType,
  AttendeePresence,
  AttendeeType
  COMMENT 'Type of attendee Account, HCP, â€¦',
  ContentID,
  ContentDesc,
  ContentType,
  KeyMessagesDetailsId
  COMMENT 'Unique Key for this record',
  KeyMessagesDetailsIdNumHash,
  PageReaction
  COMMENT 'Positive or Negative Reaction to Message',
  PageReaction_LOV
  COMMENT 'Positive or Negative Reaction to Message',
  PageReactionRemark,
  PageDuration
  COMMENT 'Duration in seconds',
  Country
  COMMENT 'Country Code Used to Partition Data',
  PartitionCode
  COMMENT 'Partition Code used to partition data in to files',
  SourceTable,
  IsON_QA_PBI
  COMMENT 'Does row is pushed to QA model',
  IsON_PROD_PBI
  COMMENT 'Does row is pushed to PROD model'
"""
view_comment = """
  COMMENT 'The pbi_views_keymessages_t table contains data related to key messages delivered by sales representatives to accounts. It includes information such as date, sales representative ID, cycle ID, sales territory ID, key messages ID, account ID, call type, and call ID. This table serves as a record of interactions between sales reps and accounts, providing insights into communication strategies and account engagement. The data in this table is crucial for analyzing sales performance, identifying successful messaging tactics, and optimizing customer relationships.'
"""
view_definition = f"""
(
    select
        COALESCE(
            c.calldatekey,
            date_format(k.calldate, 'yyyyMMdd')
        ) as DateKey,
        TO_TIMESTAMP(
            string(
                COALESCE(
                    c.calldatekey,
                    date_format(k.calldate, 'yyyyMMdd')
                )
            ),
            'yyyyMMdd'
        ) AS Date,
        COALESCE(rs.RelatedSalesRepId, c.SalesRepId) AS SalesRepId --knitting
,
        xxhash64(COALESCE(rs.RelatedSalesRepId, c.SalesRepId)) as SalesRepIdNumHash --knitting
,
        c.CycleId,
        xxhash64(c.CycleId) as CycleIdNumHash,
CASE
            WHEN k.Source = 'Newspage_PH' THEN c.salesterritoryid
            WHEN k.Source = 'Universal'
            AND k.Country = 'DE' THEN acc.SalesTerritoryId
            ELSE COALESCE(ut.salesterritoryid, c.salesterritoryid)
        END AS salesterritoryid -- , COALESCE(ut.salesterritoryid, c.salesterritoryid) AS salesterritoryid                                             --knitting change 
,
CASE
            WHEN k.Source = 'Newspage_PH' THEN xxhash64(c.salesterritoryid)
            WHEN k.Source = 'Universal'
            AND k.Country = 'DE' THEN xxhash64(acc.SalesTerritoryId)
            ELSE xxhash64(
                COALESCE(ut.salesterritoryid, c.salesterritoryid)
            )
        END AS SalesTerritoryIdNumHash -- , xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
,
        k.KeyMessagesId,
        xxhash64(k.KeyMessagesId) as KeyMessagesIdNumHash,
        k.TxnKey,
        COALESCE(rc.relatedcustomerid, c.AccountId) AS AccountId --knitting
,
        xxhash64(COALESCE(rc.relatedcustomerid, c.AccountId)) as AccountIdNumHash --knitting
,
        c.CallType,
        c.CallType_LOV,
        k.country || c.calltype_LOV as CountryCodeCallTypeLOV,
        COALESCE(rc.relatedcustomerid, k.ExecAccountId) AS ExecAccountId --knitting
,
        xxhash64(COALESCE(rc.relatedcustomerid, k.ExecAccountId)) as ExecAccountIdNumHash --knitting
,
        c.AccountExternalId14NumHash,
        k.CallId,
        xxhash64(k.CallId) as CallIdNumHash --,c.ExecAccountIdNumHash_calldatekey
,
        IF(k.source = 'Universal', xxhash64(k.execaccountid || '_' || date_format(k.calldate, 'yyyyMMdd')), c.ExecAccountIdNumHash_calldatekey) AS ExecAccountIdNumHash_calldatekey,
        c.AccountExternalId14NumHash_calldatekey,
        COALESCE(erp.relatedproductid, k.ExecProductId) AS ExecProductId --knitting
,
        xxhash64(COALESCE(erp.relatedproductid, k.ExecProductId)) as ExecProductIdNumHash --knitting
,
        xxhash64(k.CallId) || xxhash64(COALESCE(erp.relatedproductid, k.ExecProductId)) 
        AS CallProductDetailing
,
        k.PresentationId,
        xxhash64(k.PresentationId) as PresentationIdNumHash,
        k.KeyMessage,
        k.Duration,
        k.Source,
        k.Reaction,
        k.Reaction_LOV,
        k.Response1,
        k.Response2,
        k.Response3,
        k.Response4,
        k.Response5,
        k.Response6,
        k.PowerDetailing,
        k.DetailingType,
        k.AttendeePresence,
        k.AttendeeType,
        k.ContentID,
        k.ContentDesc,
        k.ContentType,
        kd.KeyMessagesDetailsId,
        xxhash64(kd.KeyMessagesDetailsId) as KeyMessagesDetailsIdNumHash,
        kd.PageReaction,
        kd.PageReaction_LOV,
        kd.PageReactionRemark,
        kd.PageDuration,
        k.Country,
        COALESCE(rp.newPartition, k.PartitionCode) AS PartitionCode --knitting
,
        'KeyMessages' as SourceTable,
        k.IsON_QA_PBI,
        k.IsON_PROD_PBI
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_keymessages k
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = k.CallId
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_keymessagesdetails kd on k.KeyMessagesId = kd.KeyMessagesId
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON k.partitioncode = rp.oldpartition
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON k.ExecProductId = erp.productid
        and k.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON k.execaccountid = rc.customerid
        and k.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON c.SalesRepId = rs.salesrepid
        and k.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
        and ut.IsLatest = 1
        and ut.IsCurrent = 1
        LEFT JOIN (
            SELECT
                ExecAccountId,
                SalesTerritoryId,
                SalesTerritorySrcId,
                Country,
                Source,
                ROW_NUMBER() OVER(
                    PARTITION BY ExecAccountId
                    ORDER BY
                        StartDate DESC,
                        EndDate DESC
                ) AS rn
            FROM
                { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2
            WHERE
                source = 'Universal'
                and country = 'DE'
        ) AS acc ON k.Country = acc.Country
        AND k.Source = acc.Source
        AND acc.ExecAccountId = COALESCE(rc.relatedcustomerid, k.ExecAccountId)
        AND acc.rn = 1
    where
        --c.callstatus = 'Completed'
        (
            (
                c.calldatekey >= year(current_date()) -5 || '0101'
                and k.source != 'Universal'
            )
            or (
                date_format(k.calldate, 'yyyyMMdd') >= year(current_date()) -5 || '0101'
                and k.source = 'Universal'
            )
        )
        and k.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
        and k.isDeleted = False
)
UNION
ALL (
    select
        a.ActivityDateKey as DateKey,
        TO_TIMESTAMP(string(a.ActivityDateKey), 'yyyyMMdd') AS Date,
        COALESCE(rs.RelatedSalesRepId, a.SalesRepId) AS SalesRepId --knitting
,
        xxhash64(COALESCE(rs.RelatedSalesRepId, a.SalesRepId)) as SalesRepIdNumHash --knitting
,
        c.CycleId,
        xxhash64(c.CycleId) as CycleIdNumHash,
        COALESCE(ut.salesterritoryid, a.salesterritoryid) AS salesterritoryid --knitting change 
,
        xxhash64(
            COALESCE(ut.salesterritoryid, a.salesterritoryid)
        ) as SalesTerritoryIdNumHash --knitting change
,
        a.DetailingId as KeyMessagesId,
        xxhash64(a.DetailingId) as KeyMessagesIdNumHash,
        NULL as TxnKey,
        COALESCE(rc.relatedcustomerid, c.AccountId) AS AccountId --knitting
,
        xxhash64(COALESCE(rc.relatedcustomerid, c.AccountId)) as AccountIdNumHash --knitting
,
        c.CallType,
        c.CallType_LOV,
        a.country || c.calltype_LOV as CountryCodeCallTypeLOV,
        COALESCE(rc.relatedcustomerid, c.ExecAccountId) AS ExecAccountId --knitting
,
        xxhash64(COALESCE(rc.relatedcustomerid, c.ExecAccountId)) as ExecAccountIdNumHash --knitting
,
        c.AccountExternalId14NumHash,
        c.CallId,
        xxhash64(c.CallId) as CallIdNumHash,
        c.ExecAccountIdNumHash_calldatekey,
        c.AccountExternalId14NumHash_calldatekey,
        COALESCE(erp.relatedproductid, a.ExecProductId) AS ExecProductId --knitting
,
        xxhash64(COALESCE(erp.relatedproductid, a.ExecProductId)) as ExecProductIdNumHash --knitting
,       xxhash64(c.CallId) || xxhash64(COALESCE(erp.relatedproductid, a.ExecProductId)) 
        AS CallProductDetailing
,
        a.PresentationId,
        xxhash64(a.PresentationId) as PresentationIdNumHash,
case
            when e.presentationname = 'QUICK DETAILING'
            or e.presentationname = 'POWER DETAILING' then case
                when d.Brand is null then d.ProductDisplayName
                else d.Brand
            end
            else e.presentationname
        end as KeyMessage,
        a.DetailingSeconds as Duration,
        a.Source,
        'No reaction' as Reaction,
        'No reaction' as Reaction_LOV,
        null as Response1,
        null as Response2,
        null as Response3,
        null as Response4,
        null as Response5,
        null as Response6,
        null as PowerDetailing,
        null as DetailingType,
        null as AttendeePresence,
        null as AttendeeType,
        null as ContentID,
        null as ContentDesc,
        null as ContentType,
        null as KeyMessagesDetailsId,
        null as KeyMessagesDetailsIdNumHash,
        null as PageReaction,
        null as PageReaction_LOV,
        null as PageReactionRemark,
        null as PageDuration,
        a.Country,
        COALESCE(rp.newPartition, p.PartitionCode) AS PartitionCode --knitting
,
        'Detailing' as SourceTable,
        a.IsON_QA_PBI,
        a.IsON_PROD_PBI
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_detailing a
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_callattendee b on a.callattendeeid = b.callattendeeid
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = b.parentcallid
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct d on a.execproductid = d.execproductid
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_presentation e on a.presentationid = e.presentationid
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.partitioncolumn1 = a.country
        AND p.partitioncolumn2 = a.source
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON a.partitioncode = rp.oldpartition
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON a.ExecProductId = erp.productid
        and a.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON c.execaccountid = rc.customerid
        and a.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON a.SalesRepId = rs.salesrepid
        and a.source != 'Veeva'
        LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
        and ut.IsLatest = 1
        and ut.IsCurrent = 1
    where
        -- c.callstatus in ('Completed') and
        a.source in ('Cegedim 46 File')
        and a.ActivityDateKey >= year(current_date()) -5 || '0101'
        and a.IsDeleted = False
)
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_salesrep_daysoff_auto

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_salesrep_daysoff_auto"
columns_definition = """
  salesrepid COMMENT 'Foreign Key to Salesrep or salesrephistory',
  salesrepsrcid COMMENT 'Salesrep sourcekey',
  date,
  datekey COMMENT 'Foreign key to Dates Table',
  isdayoff,
  country COMMENT '2 Digit ISO Country Code',
  source COMMENT 'Name of data source',
  reasondesc COMMENT 'Reason for time off territory, Annual Leave, Sick, …',
  reasonDesc_LOV COMMENT 'Local Reason for mapping to global values',
  timeoffduration,
  comment COMMENT 'User comment field',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_salesrep_daysoff_auto in the sales_pharma_cockpit_gold schema contains data related to sales representatives time off activities. It includes information such as the date of the time off, country code, reason for time off, duration, and user comments. The table also tracks whether the time off was on a day off, the source of the data, and partition code for data organization. Additionally, it indicates if the time off information is related to a specific phase in the business process.'
"""
view_definition = f"""
select
    salesrepid,
    salesrepsrcid,
    date,
    datekey,
    isdayoff,
    country,
    source,
    reasondesc,
    reasonDesc_LOV,
    timeoffduration,
    comment,
    p.PartitionCode,
    p.IsON_QA_PBI,
    p.IsON_PROD_PBI
from
    (
        select
            s.salesrepid,
            s.salesrepsrcid,
            h.*
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s
            cross join (
                SELECT
                    *,
                    ROW_NUMBER() OVER (
                        PARTITION BY Country,
                        Source,
                        datekey,
                        isdayoff
                        ORDER BY
                            Country
                    ) AS rn
                FROM
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_holidays
            ) h
        where
            s.channel in ('Pharmacy', 'Both')
            and s.country = h.country
            and s.source = h.source
            and h.datekey between coalesce(s.startdate, 0)
            and coalesce(s.enddate, 99999999)
            and s.displayname is not null
    ) sh
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions p on p.PartitionColumn2 = sh.source
    and p.PartitionColumn1 = sh.country
where
    sh.rn = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_timeoff_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_timeoff_t"
columns_definition = """
  timeoffKey,
  SalesRepId,
  SalesRepIdNumHash,
  TimeOffDate COMMENT 'Date of Time Off Territory',
  TimeOffDateKey,
  Country 
  COMMENT '2 Digit ISO Country Code',
  Source 
  COMMENT 'Source System from which the record was acquired',
  CycleId 
  COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  ReasonCode 
  COMMENT 'Reason for Off Territory ',
  ReasonDesc 
  COMMENT 'Reason for Off Territory ',
  ReasonLocal 
  COMMENT 'Reason for Off Territory ',
  ReasonDesc_TimeOff 
  COMMENT 'Reason for Off Territory ',
  ReasonLocal_TimeOff 
  COMMENT 'Reason for Off Territory ',
  ReasonDesc_Holiday,
  ReasonLocal_Holiday,
  NationalHoliday 
  COMMENT 'Indicates the reason for time off, prioritizing local reasons if available. If the time off is not due to a weekend or other unspecified reason, it is classified as a National Holiday',
  TimeOffDesc 
  COMMENT 'Description of Time Off Territory',
  TimeOffDuration 
  COMMENT 'Duration of Time Off in 0.5 Days',
  Comment 
  COMMENT 'Comment for time off activity',
  PartitionCode 
  COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_timeoff_t contains data related to time off activities of sales representatives in different territories. It includes information such as the date of time off, country code, source system, reason for being off territory, duration of time off, and any additional comments related to the time off activity. This data is crucial for tracking sales reps availability and ensuring proper coverage in territories. The table helps in analyzing patterns of time off, identifying reasons for absence, and optimizing sales operations accordingly.'
"""
view_definition = f"""
WITH cycle AS (
    SELECT
        da.datekey,
        cy.cycleid,
        cy.country,
        cy.source,
        cy.RouteType
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_dates as da
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy on da.Date between cy.StartDate
        and cy.EndDate
    where
        cy.Channel in ('Pharmacy', 'Both')
),
source_priority AS (
    SELECT
        stack(
            3,
            'Newspage_PH',
            1,
            'Cegedim 46 File',
            2,
            'Universal',
            3
        ) AS (source, priority)
) -- ,gold_views_timeoffterritory_dedup AS
--   (SELECT *, ROW_NUMBER() OVER (PARTITION BY SalesRepId, TimeOffDateKey ORDER BY TOTSrcId DESC) AS rn
--   FROM gold_views.timeoffterritory)
SELECT
    timeoffKey,
    SalesRepId,
    SalesRepIdNumHash,
    TimeOffDate,
    TimeOffDateKey,
    Country,
    Source,
    CycleId,
    CycleIdNumHash,
    ReasonCode,
    ReasonDesc,
    ReasonLocal,
    ReasonDesc_TimeOff,
    ReasonLocal_TimeOff,
    ReasonDesc_Holiday,
    ReasonLocal_Holiday,
    CASE 
        WHEN ReasonLocal_TimeOff IS NOT NULL 
            THEN ReasonLocal_TimeOff
        WHEN ReasonDesc <> 'Weekend' 
            AND ReasonDesc <> 'Other' 
            THEN 'National Holiday'
        ELSE ReasonDesc
    END AS NationalHoliday,
    TimeOffDesc,
    TimeOffDuration,
    Comment,
    PartitionCode,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
    (
        SELECT
            q.SourcePriority,
            q.timeoffKey,
            COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting
,
            xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting
,
            q.TimeOffDate,
            q.TimeOffDateKey,
            q.Country,
            q.Source,
            c.CycleId,
            xxhash64(c.CycleId) as CycleIdNumHash,
            q.ReasonCode,
            q.ReasonDesc,
            q.ReasonLocal,
            q.ReasonDesc_TimeOff,
            q.ReasonLocal_TimeOff,
            q.ReasonDesc_Holiday,
            q.ReasonLocal_Holiday,
            q.TimeOffDesc,
            q.TimeOffDuration,
            q.Comment,
            q.PartitionCode,
            q.IsON_QA_PBI,
            q.IsON_PROD_PBI,
            DENSE_RANK() OVER (
                PARTITION BY COALESCE(rs.RelatedSalesRepSrcId, q.SalesRepSrcId),
                q.TimeoffDateKey,
                q.Country
                ORDER BY
                    q.SourcePriority
            ) AS rn
        FROM
            (
                SELECT
                    xxhash64(t.totsrcid) AS timeoffKey,
                    t.SalesRepId,
                    t.SalesRepSrcId,
                    t.TimeOffDate,
                    t.TimeOffDateKey,
                    t.Country,
                    t.Source,
                    t.ReasonCode,
                    t.ReasonDesc,
                    t.ReasonDesc_LOV as ReasonLocal,
                    t.ReasonDesc as ReasonDesc_TimeOff,
                    t.ReasonDesc_LOV as ReasonLocal_TimeOff,
                    null as ReasonDesc_Holiday,
                    null as ReasonLocal_Holiday,
                    t.TimeOffDesc,
                    t.TimeOffDuration,
                    t.Comment,
                    t.PartitionCode,
                    p.IsON_QA_PBI,
                    p.IsON_PROD_PBI,
                    1 AS SourcePriority
                FROM
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_timeoffterritory t
                    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions p ON p.PartitionColumn2 = t.source
                    and p.PartitionColumn1 = t.country
                WHERE
                    t.IsDeleted = False
                    AND (
                        t.Status is null
                        or t.Status in ('Approved', 'Pending', 'In Progress')
                    )
                    AND t.TimeOffDateKey >= year(current_date()) -5 || '0101' --AND t.rn = 1 
                UNION
                SELECT
                    null AS timeoffKey,
                    h.SalesRepId,
                    h.SalesRepSrcId,
                    h.date as TimeOffDate,
                    h.datekey as TimeOffDateKey,
                    h.Country,
                    h.Source,
                    null as ReasonCode,
                    h.ReasonDesc,
                    h.ReasonDesc_LOV as ReasonLocal,
                    null as ReasonDesc_TimeOff,
                    null as ReasonLocal_TimeOff,
                    h.ReasonDesc as ReasonDesc_Holiday,
                    h.ReasonDesc_LOV as ReasonLocal_Holiday,
                    null as TimeOffDesc,
                    h.TimeOffDuration as TimeOffDuration,
                    h.Comment,
                    h.PartitionCode,
                    h.IsON_QA_PBI,
                    h.IsON_PROD_PBI,
                    2 AS SourcePriority
                FROM
                    (
                        SELECT
                            hin.*,
                            CASE
                                WHEN sp.priority IS NULL THEN 4
                                ELSE (
                                    ROW_NUMBER() OVER (
                                        PARTITION BY COALESCE(rs.RelatedSalesRepSrcId, hin.SalesRepSrcId),
                                        hin.datekey,
                                        hin.country
                                        ORDER BY
                                            sp.priority
                                    )
                                )
                            END AS rn
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_salesrep_daysoff_auto hin
                            LEFT JOIN source_priority sp ON hin.source = sp.source
                            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON hin.SalesRepId = rs.salesrepid
                            and hin.source != 'Veeva'
                    ) h
                    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_timeoffterritory t ON t.SalesRepId = h.SalesRepId
                    AND h.datekey = t.TimeOffDateKey
                    AND t.IsDeleted = False --AND t.rn = 1
                WHERE
                    h.rn = 1
                    AND t.SalesRepId IS NULL
                    AND h.datekey >= year(current_date()) -5 || '0101'
            ) q
            LEFT JOIN cycle c ON q.TimeOffDateKey = c.datekey
            AND (
                IF(q.Source = 'Cegedim 46 File', 'Newspage_PH', q.Source)
            ) = c.source
            AND q.Country = c.country
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 s ON q.SalesRepId = s.SalesRepId
            AND s.islatest
            AND s.RouteType = c.RouteType
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
            and q.source != 'Veeva'
    )
WHERE
    rn = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_displayaudit_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_displayaudit_t"
columns_definition = """
  Country COMMENT 'Country Code Used to Partition Data',
  Source COMMENT 'Source of Data',
  DateKey COMMENT 'Foreign Key to Dates Table',
  Date,
  ExecAccountId COMMENT 'Foreign Key to Account Table',
  ExecAccountIdNumHash,
  AccountExternalId14NumHash,
  ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
  ExecProductIdNumHash,
  SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
  SalesRepIdNumHash,
  SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
  SalesTerritoryIdNumHash,
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  CallType COMMENT 'Global list of call types such as Individual',
  CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV',
  IsPrimaryDisplay,
  IsSecondaryDisplay,
  BrandBlock,
  EyeLevel,
  PDOptionalFieldA,
  ShelfTray,
  WithinCategory,
  CTU,
  FSDU,
  SDOptionalFieldA,
  SDOptionalFieldB,
  ShelfHang,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_displayaudit_t contains data related to the display audit of various sales activities in the pharmaceutical industry. It includes information on the country, source of data, dates, account details, product details, sales representative details, sales territory details, call details, and display audit indicators. This data is crucial for tracking and analyzing the effectiveness of sales strategies, monitoring customer interactions, and optimizing sales performance in different regions. The table serves as a valuable resource for evaluating the impact of sales activities and making informed business decisions.'
"""
view_definition = f"""
SELECT
    q.Country,
    q.Source,
    q.DateKey,
    q.Date,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting
,
    AccountExternalId14NumHash,
    COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId --knitting
,
    xxhash64(COALESCE(erp.relatedproductid, q.ExecProductId)) as ExecProductIdNumHash --knitting
,
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS salesrepid --knitting
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting
,
IF(q.Source = 'Newspage_PH', q.salesterritoryid, COALESCE(ut.salesterritoryid, q.salesterritoryid))
AS salesterritoryid --knitting change 
,
IF( q.Source = 'Newspage_PH', xxhash64(q.salesterritoryid), xxhash64(
            COALESCE(ut.salesterritoryid, q.salesterritoryid)
        )
    )  AS SalesTerritoryIdNumHash --knitting change
,
    q.CycleId,
    q.CycleIdNumHash,
    q.CallType,
    q.CallType_LOV,
    q.country || q.calltype_LOV AS CountryCodeCallTypeLOV,
    q.IsPrimaryDisplay,
    q.IsSecondaryDisplay,
    q.PDBrandBlock AS BrandBlock,
    q.PDEyeLevel AS EyeLevel,
    q.PDOptionalFieldA,
    q.PDShelfTray AS ShelfTray ,
    q.PDWithinCategory AS WithinCategory,
    q.SDCTU AS CTU,
    q.SDFSDU AS FSDU,
    q.SDOptionalFieldA,
    q.SDOptionalFieldB,
    q.SDShelfHang AS ShelfHang,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        SELECT
            d.Country,
            d.Source,
            d.ActivityDateKey as DateKey,
            TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') as Date,
            d.ExecAccountId,
            xxhash64(d.ExecAccountId) as ExecAccountIdNumHash,
            d.ExecProductId,
            xxhash64(d.ExecProductId) as ExecProductIdNumHash,
            fc.AccountExternalId14NumHash as AccountExternalId14NumHash,
            d.SalesRepId,
            xxhash64(d.SalesRepId) as SalesRepIdNumHash,
            d.SalesTerritoryId,
            xxhash64(d.SalesTerritoryId) as SalesTerritoryIdNumHash,
            fc.CycleId,
            xxhash64(fc.CycleId) as CycleIdNumHash,
            fc.CallType,
            fc.CallType_LOV,
            MAX(IF(d.PDBrandBlock + d.PDEyeLevel + d.PDOptionalFieldA + d.PDShelfTray + d.PDWithinCategory > 0, 1, 0)) AS IsPrimaryDisplay,
            MAX(IF(d.SDCTU + d.SDFSDU + d.SDOptionalFieldA + d.SDOptionalFieldB + d.SDShelfHang > 0, 1, 0)) AS IsSecondaryDisplay,
            MAX(d.PDBrandBlock) AS PDBrandBlock,
            MAX(d.PDEyeLevel) AS PDEyeLevel,
            MAX(d.PDOptionalFieldA) AS PDOptionalFieldA,
            MAX(d.PDShelfTray) AS PDShelfTray,
            MAX(d.PDWithinCategory) AS PDWithinCategory,
            MAX(d.SDCTU) AS SDCTU,
            MAX(d.SDFSDU) AS SDFSDU,
            MAX(d.SDOptionalFieldA) AS SDOptionalFieldA,
            MAX(d.SDOptionalFieldB) AS SDOptionalFieldB,
            MAX(d.SDShelfHang) AS SDShelfHang,
            d.PartitionCode,
            d.IsON_QA_PBI,
            d.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_displayaudit d
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
        WHERE
            d.ActivityDateKey >= year(current_date()) -5 || '0101'
        GROUP BY
            d.Country,
            d.Source,
            d.ActivityDateKey,
            TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd'),
            d.ExecAccountId,
            xxhash64(d.ExecAccountId),
            AccountExternalId14NumHash,
            d.ExecProductId,
            xxhash64(d.ExecProductId),
            d.SalesRepId,
            xxhash64(d.SalesRepId),
            d.SalesTerritoryId,
            xxhash64(d.SalesTerritoryId),
            fc.CycleId,
            xxhash64(fc.CycleId),
            fc.CallType,
            fc.CallType_LOV,
            d.PartitionCode,
            d.IsON_QA_PBI,
            d.IsON_PROD_PBI
        UNION
        ALL
        SELECT
            d.Country,
            d.Source,
            d.ActivityDateKey as DateKey,
            TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') as Date,
            d.ExecAccountId,
            xxhash64(d.ExecAccountId) as ExecAccountIdNumHash,
            AccountExternalId14NumHash,
            d.ExecProductId,
            xxhash64(d.ExecProductId) as ExecProductIdNumHash,
            d.SalesRepId,
            xxhash64(d.SalesRepId) as SalesRepIdNumHash,
            d.SalesTerritoryId,
            xxhash64(d.SalesTerritoryId) as SalesTerritoryIdNumHash,
            fc.CycleId,
            xxhash64(fc.CycleId) as CycleIdNumHash,
            fc.CallType,
            fc.CallType_LOV,
            IF(p.isPrimaryDisplay = 1, InStock, 0) AS IsPrimaryDisplay,
            IF(p.isSecondaryDisplay = 1, InStock, 0) AS IsSecondaryDisplay,
            null as PDBrandBlock,
            null as PDEyeLevel,
            null as PDOptionalFieldA,
            null as PDShelfTray,
            null as PDWithinCategory,
            null as SDCTU,
            null as SDFSDU,
            null as SDOptionalFieldA,
            null as SDOptionalFieldB,
            null as SDShelfHang,
            d.PartitionCode,
            d.IsON_QA_PBI,
            d.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_distributionaudit d
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct p on d.ExecProductId = p.ExecProductId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
        where
            (
                p.isPrimaryDisplay = 1
                or p.isSecondaryDisplay = 1
            )
            and d.ActivityDateKey >= year(current_date()) -5 || '0101'
            and d.isDeleted = False
    ) q --adding here knitting
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON q.ExecProductId = erp.productid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1 --end of knitting
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_surveys

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_surveys"
columns_definition = """
  SurveyId COMMENT 'Foreign Key to Survey Table',
  SurveyIdNumHash,
  SurveySrcId COMMENT 'Local system key',
  SurveyQuestionId COMMENT 'Foreign Key to SurveyQuestion Table',
  SurveyQuestionSrcId COMMENT 'Local system key',
  QuestionResponseId COMMENT 'Unique Key of record',
  QuestionResponseSrcId COMMENT 'Unique Key of record',
  Country COMMENT '2 digit country code',
  Source COMMENT 'Source CRM System',
  IsDeleted COMMENT 'System flag this show if record is soft deleted',
  CreatedDate COMMENT 'Date record was created',
  QuestionResponseDate COMMENT 'Date record was created',
  QuestionResponseDateInt,
  LastModifiedDate COMMENT 'Date that record was last modified',
  ETLDate COMMENT 'Date record was processed in the sales execution pipeline',
  SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
  SalesRepIdNumHash,
  SalesRepSrcId COMMENT 'Salesrep sourcekey',
  ExecProductId COMMENT 'Foreign Key to ExecProduct Table',
  ExecProductIdNumHash,
  ExecProductSrcId COMMENT 'Foreign Key to ExecProduct Table',
  accountID COMMENT 'Unique Key for Account',
  ExecAccountId,
  ExecAccountIdNumHash,
  SalesTerritoryId,
  SalesTerritoryIdNumHash,
  AccountExternalId14NumHash,
  SurveyName COMMENT 'Name of Survey',
  StartDate COMMENT 'Start Date for this survey to be valid',
  StartDateInt,
  EndDate COMMENT 'End Date for this survey',
  AssignmentType COMMENT 'Survey assignment type',
  Status COMMENT 'Status based on approval process',
  EnableEmployeeComment COMMENT 'Comment ',
  SurveyQuestion COMMENT 'Name of Question',
  QuestionOrder COMMENT 'Order to ask questions',
  IsCoachingObjectiveQuestion COMMENT 'Related to Coaching',
  QuestionType COMMENT 'Question Type',
  SurveyResponse COMMENT 'Survey Response',
  SurveyResponseDecimal,
  AdditionalComment COMMENT 'Additional Comment about the response',
  MaxScore COMMENT 'Mxximum Response Score',
  -- newspage specific start
  CallId,
  CallIdNumHash,
  CallSrcId,
  CallType,
  CallType_LOV,
  QuestionGroupDesc,
  ParentSurveyQuestion,
  SurveyResponseCode,
  Score,
  -- newspage specific end
  PartitionCode COMMENT 'Partition Code used to partition data in to files', 
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The pbi_views_surveys table contains data related to survey responses, including information on the survey, survey questions, question responses, country codes, CRM system sources, record deletion status, creation and modification dates, ETL processing dates, and references to sales representatives and executive products. This table serves as a central repository for tracking and analyzing customer feedback and engagement, providing valuable insights for sales and marketing strategies. It enables the business to monitor survey trends, measure customer satisfaction, and make data-driven decisions to enhance overall performance.'
"""
view_definition = f"""
SELECT
    q.SurveyId,
    q.SurveyIdNumHash,
    q.SurveySrcId,
    q.SurveyQuestionId,
    q.SurveyQuestionSrcId,
    q.QuestionResponseId,
    q.QuestionResponseSrcId,
    q.Country,
    q.Source,
    q.IsDeleted,
    q.CreatedDate,
    q.QuestionResponseDate,
    q.QuestionResponseDateInt,
    q.LastModifiedDate,
    q.ETLDate,
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting
,
    xxhash64(
        COALESCE(rs.RelatedSalesRepId, q.SalesRepIdNumHash)
    ) as SalesRepIdNumHash --knitting
,
    COALESCE(rs.RelatedSalesRepSrcId, q.salesrepsrcid) AS SalesRepSrcId --knitting
,
    COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId --knitting
,
    xxhash64(
        COALESCE(erp.relatedproductid, q.ExecProductIdNumHash)
    ) as ExecProductIdNumHash --knitting
,
    COALESCE(erp.RelatedProductSrcId, q.ExecProductSrcId) AS ExecProductSrcId --knitting
,
    COALESCE(rc.relatedcustomerid, q.accountID) AS accountID --knitting
,
    COALESCE(rc.relatedcustomerid, q.accountID) AS ExecAccountId --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.accountID)) as ExecAccountIdNumHash --knitting
,
    IF(q.Source = 'Newspage_PH', q.salesterritoryid, COALESCE(ut.salesterritoryid, q.salesterritoryid)) AS SalesTerritoryId,
    IF(q.Source = 'Newspage_PH', xxhash64(q.salesterritoryid), xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid))) AS SalesTerritoryIdNumHash,
    AccountExternalId14NumHash,
    q.SurveyName,
    q.StartDate,
    q.StartDateInt,
    q.EndDate,
    q.AssignmentType,
    q.Status,
    q.EnableEmployeeComment,
    q.SurveyQuestion,
    q.QuestionOrder,
    q.IsCoachingObjectiveQuestion,
    q.QuestionType,
    q.SurveyResponse,
    q.SurveyResponseDecimal,
    q.AdditionalComment,
    q.MaxScore,
    q.CallId,
    q.CallIdNumHash,
    q.CallSrcId,
    q.CallType,
    q.CallType_LOV,
    q.QuestionGroupDesc,
    q.ParentSurveyQuestion,
    q.SurveyResponseCode,
    q.Score,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        select
            s.SurveyId,
            xxhash64(s.SurveyId) as SurveyIdNumHash,
            s.SurveySrcId,
            sq.SurveyQuestionId,
            sq.SurveyQuestionSrcId,
            qr.QuestionResponseId,
            qr.QuestionResponseSrcId,
            s.Country,
            s.Source,
            s.IsDeleted,
            s.CreatedDate,
            qr.CreatedDate AS QuestionResponseDate,
            cast(
                left(
                    cast(replace(qr.CreatedDate, '-', '') as string),
                    8
                ) as int
            ) QuestionResponseDateInt,
            s.LastModifiedDate,
            s.ETLDate,
            sr.SalesRepId,
            xxhash64(sr.SalesRepId) as SalesRepIdNumHash,
            sr.SalesRepSrcId,
            s.ExecProductId,
            xxhash64(s.ExecProductId) as ExecProductIdNumHash,
            s.ExecProductSrcId,
            st.accountID,
            ac.ExecAccountId,
            xxhash64(ac.execAccountId) as ExecAccountIdNumHash,
            qr.SalesTerritoryId,
            xxhash64(ac.ExternalId14) as AccountExternalId14NumHash,
            s.SurveyName,
            --questionID
            s.StartDate,
            --auditDateKey
            cast(
                left(cast(replace(s.StartDate, '-', '') as string), 8) as int
            ) StartDateInt,
            s.EndDate,
            s.AssignmentType,
            s.Status,
            s.EnableEmployeeComment,
            sq.SurveyQuestion,
            -- response
            sq.QuestionOrder,
            sq.IsCoachingObjectiveQuestion,
            sq.QuestionType,
            --visionType: In Call, Disrupt, Discover, Subskill
            qr.SurveyResponse,
            case
                when Ucase(SurveyResponse) in ('SI', 'YES', 'JA', '??', 'SÃ?')
                OR Ucase(SurveyResponse) like 'SI %'
                OR Ucase(SurveyResponse) like 'YES %'
                OR Ucase(SurveyResponse) like 'JA %'
                OR Ucase(SurveyResponse) like '?? %'
                OR Ucase(SurveyResponse) like 'SÃŒ %' then 1
                when Ucase(SurveyResponse) in ('NO', 'NEIN', '???', 'NÃƒO')
                OR Ucase(SurveyResponse) like 'NO %'
                OR Ucase(SurveyResponse) like 'NEIN %'
                OR Ucase(SurveyResponse) like '??? %'
                OR Ucase(SurveyResponse) like 'NÃƒO %' then 0
            end SurveyResponseDecimal,
            qr.AdditionalComment,
            --qr. Score,
            qr.MaxScore,
            -- newspage specific start
            null as CallId,
            null as CallIdNumHash,
            null as CallSrcId,
            null as CallType,
            null as CallType_LOV,
            null as QuestionGroupDesc,
            null as ParentSurveyQuestion,
            null as SurveyResponseCode,
            null as Score,
            -- newspage specific end
            p.PartitionCode,
            s.IsON_QA_PBI,
            s.IsON_PROD_PBI
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_survey s
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_surveyQuestion sq on s.SurveyId = sq.SurveyId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_questionResponse qr on sq.SurveyQuestionId = qr.SurveyQuestionId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_surveytarget st on qr.SurveyTargetId = st.SurveyTargetId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr on st.SalesRepId = sr.SalesRepId
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions as p on p.PartitionColumn1 = s.Country
            and p.PartitionColumn2 = s.Source
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct pr on pr.execproductid = s.execproductid
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 AS ac ON st.accountid = ac.accountid
        where
            s.Source like 'Veeva%'
            AND sr.Channel in ('Pharmacy', 'Both') --and s.DQ = 1
            and st.Status = 'Submitted_vod' --others: : Development_vod, Saved_vod, Late_Submission_vod, Pending_vod, 
            and s.Status in ('Published_vod')
            and sr.IsLatest = 'true'
            AND ac.IsLatest = 'true'
            and s.IsDeleted = False
        UNION
        ALL
        select
            -- newspage
            s.SurveyId,
            xxhash64(s.SurveyId) as SurveyIdNumHash,
            s.SurveySrcId,
            sq.SurveyQuestionId,
            sq.SurveyQuestionSrcId,
            qr.QuestionResponseId,
            qr.QuestionResponseSrcId,
            s.Country,
            s.Source,
            s.IsDeleted,
            s.CreatedDate,
            qr.CreatedDate AS QuestionResponseDate,
            cast(
                left(
                    cast(replace(qr.CreatedDate, '-', '') as string),
                    8
                ) as int
            ) QuestionResponseDateInt,
            s.LastModifiedDate,
            s.ETLDate,
            qr.SalesRepId,
            xxhash64(qr.SalesRepId) as SalesRepIdNumHash,
            qr.SalesRepSrcId,
            null as ExecProductId,
            xxhash64(null) as ExecProductIdNumHash,
            null as ExecProductSrcId,
            qr.AccountID,
            qr.AccountID AS ExecAccountId,
            xxhash64(qr.AccountId) as ExecAccountIdNumHash,
            qr.SalesTerritoryId,
            fc.AccountExternalId14NumHash,
            s.SurveyName,
            s.StartDate,
            cast(
                left(cast(replace(s.StartDate, '-', '') as string), 8) as int
            ) StartDateInt,
            s.EndDate,
            s.AssignmentType,
            s.Status,
            s.EnableEmployeeComment,
            sq.SurveyQuestion,
            sq.QuestionOrder,
            sq.IsCoachingObjectiveQuestion,
            sq.QuestionType,
            qr.SurveyResponse,
            null as SurveyResponseDecimal,
            qr.AdditionalComment,
            --qr. Score,
            qr.MaxScore,
            -- newspage specific start
            qr.CallId,
            xxhash64(qr.CallId) as CallIdNumHash,
            qr.CallSrcId,
            fc.CallType,
            fc.CallType_LOV,
            sq.QuestionGroupDesc,
            sqp.SurveyQuestion,
            -- parent SurveyQuestion
            qr.SurveyResponseCode,
            qr.Score,
            -- newspage specific end
            p.PartitionCode,
            s.IsON_QA_PBI,
            s.IsON_PROD_PBI
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_survey s
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_surveyQuestion sq on s.SurveyId = sq.SurveyId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_surveyQuestion sqp on sqp.SurveyQuestionId = sq.ParentSurveyQuestionId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_questionResponse qr on sq.SurveyQuestionId = qr.SurveyQuestionId
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on fc.callid = qr.callid
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions as p on p.PartitionColumn1 = s.Country
            and p.PartitionColumn2 = s.Source
        where
            s.Status in ('Published_vod')
            and s.IsDeleted = False
            and s.Source = 'Newspage_PH'
    ) q --adding here knitting
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON q.ExecProductId = erp.productid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1 --end of knitting
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_survey_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_survey_t"
columns_definition = """
  SurveyId 
  COMMENT 'Unique key for this Audit Record', 
  SurveyIdNumHash, 
  Question COMMENT 'Response',
  SurveyName 
  COMMENT 'Integer Call Id taken from CallSrcId', 
  ExecAccountId
  COMMENT 'Key to ExecAccount', 
  ExecAccountIdNumHash,
  AccountExternalId14NumHash, 
  AccountId,
  AccountIdNumHash, 
  SalesRepId 
  COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
  SalesRepIdNumHash, 
  SalesTerritoryId
  COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
  SalesTerritoryIdNumHash, 
  SurveyDateKey 
  COMMENT 'Foreign key to Dates Table', SurveyDate, 
  Response
  COMMENT 'Response', 
  ResponseDecimal 
  COMMENT 'Detailing Duration in Seconds', 
  VisionScore
  COMMENT 'Vision Score', 
  SurveyType 
  COMMENT 'Vision Score Type', 
  VisionTarget, 
  SurveyCategory
  COMMENT 'Vision Score Category', 
  ScorecardName 
  COMMENT 'Name of this Vision Scorecard',
  SurveyTypeClass 
  COMMENT 'Class', 
  CycleId 
  COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash, 
  PeriodLastCall, 
  CallId, 
  CallIdNumHash, 
  CallType
  COMMENT 'Global list of call types such as Individual', 
  CallType_LOV
  COMMENT 'Local list of call types that need to be mapped to the global values',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of country and call_type_LOV', 
  QuestionGroupDesc,
  ParentSurveyQuestion, 
  SurveyResponseCode, 
  SurveyResponse, 
  Score, 
  Brand, 
  Brand_LOV, 
  Measurement,
  AchievedPercentage, 
  VisionKey, 
  ScorecardSrcId 
  COMMENT 'Key from Source System', 
  LineCD, 
  Country
  COMMENT 'Country Code Used to Partition Data', 
  Source COMMENT 'Source of Data', 
  PartitionCode
  COMMENT 'Partition Code used to partition data in to files', 
  IsON_QA_PBI, 
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_survey_t contains data related to surveys conducted within the sales pharma domain. It includes information such as survey IDs, responses, account IDs, sales representative IDs, survey dates, response details, vision scores, and survey types. This data is crucial for analyzing customer feedback, tracking sales performance, and evaluating the effectiveness of sales strategies. The table serves as a valuable resource for understanding customer perceptions, identifying trends, and making informed business decisions.'
"""
view_definition = f"""
SELECT
    q.SurveyId,
    q.SurveyIdNumHash,
    q.response,
    q.QuestionId,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting
,
    AccountExternalId14NumHash,
    COALESCE(rc.relatedcustomerid, q.accountID) AS AccountId --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.accountID)) as AccountIdNumHash --knitting
,
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting
,
IF(q.Source = 'Newspage_PH', q.salesterritoryid, COALESCE(ut.salesterritoryid, q.salesterritoryid)) AS salesterritoryid --knitting change 
,
IF(q.Source = 'Newspage_PH', xxhash64(q.salesterritoryid), xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid))) AS SalesTerritoryIdNumHash --knitting change
,
    q.auditdatekey,
    q.auditdate,
    q.response AS Response,
    q.VisionRepCheck,
    q.VisionScore,
    q.visiontype,
    q.VisionTarget,
    q.SurveyCategory,
    q.ScorecardName,
    q.QuestionClass,
    q.CycleId,
    q.CycleIdNumHash,
    q.PeriodLastCall,
    q.CallId,
    q.CallIdNumHash,
    q.CallType,
    q.CallType_LOV,
    q.country || q.calltype_LOV as CountryCodeCallTypeLOV,
    q.QuestionGroupDesc,
    q.ParentSurveyQuestion,
    q.SurveyResponseCode,
    q.SurveyResponse,
    q.Score,
    q.Brand,
    q.Brand_LOV,
    q.Measurement,
    q.AchievedPercentage,
    q.VisionKey,
    q.ScorecardSrcId,
    q.LineCD,
    q.Country,
    q.Source,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        select
            v.AuditId as SurveyId,
            xxhash64(v.AuditId) as SurveyIdNumHash,
            v.response,
            v.QuestionId,
            v.ExecAccountId,
            xxhash64(v.execaccountid) as ExecAccountIdNumHash,
            c.AccountExternalId14NumHash,
            a.accountId,
            xxhash64(a.accountId) as AccountIdNumHash,
            v.SalesRepId,
            xxhash64(v.salesrepid) as SalesRepIdNumHash,
            v.SalesTerritoryId,
            xxhash64(v.salesterritoryid) as SalesTerritoryIdNumHash,
            v.auditdatekey,
            TO_TIMESTAMP(string(v.auditdatekey), 'yyyyMMdd') AS auditdate,
            null,
            v.VisionRepCheck,
            IF(v.source = 'Newspage_PH', v.AchievedScore, v.VisionScore) AS VisionScore,
            v.visiontype,
            CASE
                WHEN v.source = 'Newspage_PH' THEN TargetScore
                WHEN VisionWeight IS NULL THEN 0
                ELSE cast(v.VisionWeight AS int)
            END AS VisionTarget,
            v.VisionCategory AS SurveyCategory,
            v.ScorecardName,
            v.QuestionClass --QuestionClass
,
            c.cycleid,
            xxhash64(c.cycleid) as CycleIdNumHash,
            CASE
                WHEN c.calldatekey = MAX(c.calldatekey) OVER(
                    PARTITION BY c.cycleid,
                    c.execaccountid,
                    c.salesrepid
                ) THEN 'Y'
                ELSE 'N'
            END AS PeriodLastCall -- newspage specific start
,
            null as CallId,
            null as CallIdNumHash,
            null as CallType,
            null as CallType_LOV,
            null as QuestionGroupDesc,
            null as ParentSurveyQuestion,
            null as SurveyResponseCode,
            null as SurveyResponse,
            null as Score,
            v.Brand,
            v.Brand_LOV,
            v.Measurement,
            v.AchievedPercentage / 100.0 as AchievedPercentage,
            v.VisionKey,
            v.ScorecardSrcId,
            RIGHT(
                v.AuditSrcId,
                length(v.AuditSrcId) - CHARINDEX('_', v.AuditSrcId)
            ) as LineCD -- newspage specific end
,
            v.country,
            v.source,
            v.PartitionCode,
            v.IsON_QA_PBI,
            v.IsON_PROD_PBI
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_visionstoreaudit v
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = v.callid
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = v.ExecAccountId
        where
            v.auditdatekey >= year(current_date()) -5 || '0101'
            and a.IsLatest = 'true'
            and v.isDeleted = False
        union
        select
            SurveyId,
            SurveyIdNumHash,
            SurveyQuestion,
            SurveyName,
            ExecAccountId,
            xxhash64(execAccountId) as ExecAccountIdNumHash,
            AccountExternalId14NumHash,
            AccountId,
            xxhash64(accountId) as AccountIdNumHash,
            SalesRepId,
            xxhash64(SalesRepId) as SalesRepIdNumHash,
            SalesTerritoryId,
            xxhash64(salesterritoryid) as SalesTerritoryIdNumHash,
            QuestionResponseDateInt,
            TO_TIMESTAMP(string(QuestionResponseDateInt), 'yyyyMMdd') AS QuestionResponseDate,
            SurveyResponse,
            SurveyResponseDecimal,
            null,
            QuestionType,
            0,
            null,
            null,
            null --QuestionClass
,
            null,
            null,
            null -- newspage specific start
,
            CallId,
            CallIdNumHash,
            CallType,
            CallType_LOV,
            QuestionGroupDesc,
            ParentSurveyQuestion,
            SurveyResponseCode,
            SurveyResponse,
            Score,
            null as Brand,
            null as Brand_LOV,
            null as Measurement,
            null as AchievedPercentage,
            null as VisionKey,
            null as ScorecardSrcId,
            null as LineCD -- newspage specific end
,
            Country,
            Source,
            PartitionCode,
            IsON_QA_PBI,
            IsON_PROD_PBI
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_surveys
        where
            QuestionResponseDateInt >= year(current_date()) -5 || '0101'
    ) q --adding here knitting
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1 --end of knitting
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_posmaudit_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_posmaudit_t"
columns_definition = """
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  ExecAccountId COMMENT 'Key to ExecAccount',
  ExecAccountIdNumHash,
  ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
  ExecProductIdNumHash,
  SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
  SalesRepIdNumHash,
  SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
  SalesTerritoryIdNumHash,
  ActivityDateKey COMMENT 'Foreign Key to Dates Table',
  ActivityDate,
  Country COMMENT 'Source of Data',
  Source COMMENT 'Source of Data',
  isAudited COMMENT 'Was the SKU Audited',
  isCompliant COMMENT 'Is Compliant to Audit Criteria',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The pbi_views_posmaudit_t table contains data related to POS (Point of Sale) audits conducted on products. It includes information on the cycle, executive accounts, products, sales representatives, sales territories, activity dates, country of origin, data sources, audit status, and partition codes. The table helps track the compliance of products to audit criteria and provides insights into the quality assurance process for different stages of product development and distribution.'
"""
view_definition = f"""
select
    q.CycleId,
    q.CycleIdNumHash,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId --knitting
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting
,
    COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId --knitting
,
    xxhash64(COALESCE(erp.relatedproductid, q.ExecProductId)) as ExecProductIdNumHash --knitting
,
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting
,
    COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid --knitting change 
,
    xxhash64(
        COALESCE(ut.salesterritoryid, q.salesterritoryid)
    ) as SalesTerritoryIdNumHash --knitting change
,
    q.ActivityDateKey,
    q.ActivityDate,
    q.Country,
    q.Source,
    q.isAudited,
    q.isCompliant,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
from
    (
        select
            pa.CycleId,
            xxhash64(pa.CycleId) as CycleIdNumHash,
            pa.ExecAccountId,
            xxhash64(pa.ExecAccountId) as ExecAccountIdNumHash,
            pa.ExecProductId,
            xxhash64(pa.ExecProductId) as ExecProductIdNumHash,
            pa.SalesRepId,
            xxhash64(pa.SalesRepId) as SalesRepIdNumHash,
            pa.SalesTerritoryId,
            xxhash64(pa.SalesTerritoryId) as SalesTerritoryIdNumHash,
            pa.ActivityDateKey,
            TO_TIMESTAMP(string(pa.ActivityDateKey), 'yyyyMMdd') AS ActivityDate,
            pa.Country,
            pa.Source,
            pa.isAudited,
            pa.isCompliant,
            pa.PartitionCode,
            pa.IsON_QA_PBI,
            pa.IsON_PROD_PBI
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_posmaudit pa
        where
            pa.ActivityDateKey >= year(current_date()) -5 || '0101'
            and pa.isDeleted = False
    ) q
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid
    and q.source != 'Veeva' --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execrelatedproduct erp ON q.ExecProductId = erp.productid
    and q.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
    and q.source != 'Veeva' --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_routeexecution_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_routeexecution_t"
columns_definition = """
  RoutePlanId COMMENT 'Integer RoutePlanId',
  RoutePlanIdNumHash,
  RouteId COMMENT 'Integer RouteId',
  RouteIdNumHash,
  VisitDateKey COMMENT 'DateTime of Planned Visit in the INT format',
  VisitDate,
  VisitConfirmationStatus COMMENT 'Status of the visit confirmation',
  SalesRepId COMMENT 'Foreign Key to SalesRep',
  SalesRepIdNumHash,
  ExecAccountId COMMENT 'Foreign Key to SalesRep',
  ExecAccountIdNumHash,
  Source COMMENT 'Source of Data',
  Country,
  callid COMMENT 'Primary Key for the Call, which is a composite key consisting of a code for the source + CallSrcId',
  callidNumHash,
  PartitionCode COMMENT 'Partition Code used to partition data in to files', 
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_routeexecution_t contains data related to the execution of planned routes by sales representatives. It includes information such as route IDs, visit dates, sales representative IDs, source of data, country, call IDs, and partition codes. This data is crucial for tracking and analyzing the performance of sales reps in executing their planned routes. Additionally, it provides insights into the distribution of sales activities across different sources and countries.'
"""
view_definition = f"""
SELECT
    q.RoutePlanId,
    q.RoutePlanIdNumHash,
    q.RouteId,
    q.RouteIdNumHash,
    q.VisitDateKey,
    q.VisitDate,
    q.VisitConfirmationStatus,
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting change
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting change
,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId --knitting change 
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting change
,
    q.Source,
    q.Country,
    q.callid,
    q.callidNumHash,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        SELECT
            rp.RoutePlanId,
            xxhash64(rp.RoutePlanId) as RoutePlanIdNumHash,
            rp.RouteId,
            xxhash64(rp.RouteId) as RouteIdNumHash,
            rp.VisitDateKey,
            TO_TIMESTAMP(string(rp.VisitDateKey), 'yyyyMMdd') AS VisitDate,
            rp.VisitConfirmationStatus,
            rp.SalesRepId,
            xxhash64(rp.SalesRepId) as SalesRepIdNumHash,
            rp.ExecAccountId,
            xxhash64(rp.ExecAccountId) as ExecAccountIdNumHash,
            rp.Source,
            rp.Country,
            c.callid,
            xxhash64(c.callid) as callidNumHash,
            rp.PartitionCode,
            rp.IsON_QA_PBI,
            rp.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_routeplan rp
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t c ON c.ExecAccountId = rp.ExecAccountId
            AND c.CallDateKey = rp.VisitDateKey
            AND c.SalesRepId = rp.SalesRepId
            AND c.callstatus = 'Completed'
        WHERE
            rp.VisitDateKey >= year(current_date()) -5 || '0101'
            and rp.isDeleted = False
        GROUP BY
            rp.RoutePlanId,
            xxhash64(rp.RoutePlanId),
            rp.RouteId,
            xxhash64(rp.RouteId),
            rp.VisitDateKey,
            TO_TIMESTAMP(string(rp.VisitDateKey), 'yyyyMMdd'),
            rp.VisitConfirmationStatus,
            rp.SalesRepId,
            xxhash64(rp.SalesRepId),
            rp.ExecAccountId,
            xxhash64(rp.ExecAccountId),
            rp.Source,
            rp.Country,
            c.callid,
            xxhash64(c.callid),
            rp.PartitionCode,
            rp.IsON_QA_PBI,
            rp.IsON_PROD_PBI
    ) q
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_fact_posmaudit_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_fact_posmaudit_t"
columns_definition = """
  CycleId COMMENT 'Integer Call Id taken from CallSrcId', ExecAccountId
  COMMENT 'Key to ExecAccount', ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
  SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table', SalesTerritoryId
  COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table', ActivityDateKey
  COMMENT 'Foreign Key to Dates Table', Country COMMENT 'Country Code Used to Partition Data',
  Source COMMENT 'Source of Data', isAudited COMMENT 'Was the SKU Audited', isCompliant
  COMMENT 'Is Compliant to Audit Criteria', PartitionCode
"""
view_comment = """
    COMMENT 'The pbi_views_fact_posmaudit_t table contains data related to audits conducted on sales transactions within the pharmaceutical sales domain. It includes information on the sales cycle, executive account, product, sales representative, sales territory, activity date, country, data source, audit status, and compliance status. The table serves as a key source for tracking and analyzing audit outcomes and ensuring adherence to audit criteria across different sales territories and products.'
"""
view_definition = f"""
select
    pa.CycleId,
    pa.ExecAccountId,
    pa.ExecProductId,
    pa.SalesRepId,
    pa.SalesTerritoryId,
    pa.ActivityDateKey,
    pa.Country,
    pa.Source,
    pa.isAudited,
    pa.isCompliant,
    pa.PartitionCode
from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_posmaudit pa
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_med_event_fact

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_med_event_fact"
columns_definition = """
    Country
  COMMENT '2 Digit ISO Country Code',
  Channel,
  EventId
  COMMENT 'Primary Key of the event',
  EventSrcId
  COMMENT 'Key from Source System',
  EventName
  COMMENT 'Name of the event',
  Description
  COMMENT 'Text Description for Cycle',
  EventStartDate
  COMMENT 'Start Date of the event',
  EventStartDateKey
  COMMENT 'Foreign key to dates table in format YYYYMMDD',
  EventEndDate
  COMMENT 'End data for the event',
  EventEndDateKey
  COMMENT 'Foreign key to dates table in format YYYYMMDD',
  CycleId,
  Location
  COMMENT 'Venue location',
  LocalEvent
  COMMENT 'True if this is a local event',
  EventType
  COMMENT 'Appointment, Call',
  EventType_LOV
  COMMENT 'Local event types to be mapped to global values',
  RecordType
  COMMENT 'System column',
  RecordType_LOV
  COMMENT 'System column',
  Status
  COMMENT 'Active, Inactive',
  Status_LOV
  COMMENT 'Local event status to be mapped to the global values',
  ProcessForHCPSelection
  COMMENT 'Process for selecting attendees',
  LegitimateNeed
  COMMENT 'Legitimate need to run the event',
  InvitedAttendees
  COMMENT 'Number of attendees invited',
  EstimatedAttendance
  COMMENT 'Estimated attendance',
  ActualAttendance
  COMMENT 'Actual number of attendees at the event',
  AttendeesRequestingMeals
  COMMENT 'Number of attendees requesting meals',
  AttendeesWithMeals
  COMMENT 'Number of attendees requesting meals',
  HCPsWithMeals
  COMMENT 'Number of HCP who have ordered meals',
  EstimatedCost
  COMMENT 'Estimated Cost',
  CommittedCost
  COMMENT 'Committed cost in eventbudget',
  ActualCost
  COMMENT 'Actual Cost of the event',
  TotalCostPerAttendee
  COMMENT 'Total average cost per attendee',
  ActualMealCostPerAttendee
  COMMENT 'Actual average meal cost per attendee',
  AdditionalItems
  COMMENT 'Number of additional items required for event',
  DocumentationRequired
  COMMENT 'True if documentation is required for the vent',
  NumTeamMembers,
  PartitionCode
"""
view_comment = """
    COMMENT 'The table pbi_views_med_event_fact contains data related to medical events organized by the business. It includes information such as event details, location, start and end dates, event type, status, and process for selecting attendees. The table serves as a central repository for tracking and analyzing medical events, allowing the business to monitor event activities, participant selection processes, and event statuses. Data in this table helps in evaluating the success and impact of different types of medical events organized by the company.'
"""
view_definition = f"""
select
    event.Country,
    'Medical' As Channel,
    event.EventId,
    event.EventSrcId,
    event.EventName,
    event.Description,
    event.EventStartDate,
    event.EventStartDateKey,
    event.EventEndDate,
    event.EventEndDateKey,
    coalesce(member.CycleId, concat('Dummy_', event.Country)) As CycleId,
    event.Location,
    event.LocalEvent,
    event.EventType,
    event.EventType_LOV,
    event.RecordType,
    event.RecordType_LOV,
    event.Status,
    event.Status_LOV,
    event.ProcessForHCPSelection,
    event.LegitimateNeed,
    event.InvitedAttendees,
    event.EstimatedAttendance,
    event.ActualAttendance,
    event.AttendeesRequestingMeals,
    event.AttendeesWithMeals,
    event.HCPsWithMeals,
    event.EstimatedCost,
    event.CommittedCost,
    event.ActualCost,
    event.TotalCostPerAttendee,
    event.ActualMealCostPerAttendee,
    event.AdditionalItems,
    event.DocumentationRequired,
    coalesce(member.NumTeamMembers, 0) as NumTeamMembers,
    event.PartitionCode
from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_event event
    left join (
        select
            event.EventId,
            max(cycleqry.CycleId) As CycleId,
            count(distinct EventTeamMemberId) As NumTeamMembers
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_eventteammember eventteammember
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_event event on eventteammember.EventId = event.EventId --left join {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_userterritoryhistorybridge ut on eventteammember.userterritoryid = ut.userterritoryhistorybridgeid
            --left join {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_salesrephistory sr on ut.salesrephistoryid = sr.salesrephistoryid
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut on eventteammember.salesrepid = ut.salesrepid
            and event.EventStartDate between ut.StartDate
            and ut.EndDate
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr on ut.salesrepid = sr.salesrepid
            and event.EventStartDate between sr.StartDate
            and sr.EndDate
            left join (
                select
                    plan.CyclePlanId,
                    plan.SalesRepId,
                    cycle.CycleId,
                    cycle.StartDate,
                    cycle.EndDate,
                    cycle.Status
                from
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycleplan plan
                    join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycle cycle on plan.CycleId = cycle.CycleId
            ) cycleqry on sr.SalesRepId = cycleqry.SalesRepId
            and event.EventStartDate between cycleqry.StartDate
            and cycleqry.EndDate
        group by
            event.EventId
    ) member on event.EventId = member.EventId
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_med_eventteammember_fact

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_med_eventteammember_fact"
columns_definition = """
    Country
  COMMENT '2 Digit ISO Country Code',
  Channel,
  EventTeamMemberId
  COMMENT 'Primary Key for this table',
  EventTeamMemberSrcId
  COMMENT 'Key from Source System',
  EventName
  COMMENT 'Name of the event',
  EventStartDate
  COMMENT 'Start Date of the event',
  EventStartDateKey
  COMMENT 'Foreign key to dates table in format YYYYMMDD',
  EventEndDate
  COMMENT 'End data for the event',
  EventEndDateKey
  COMMENT 'Foreign key to dates table in format YYYYMMDD',
  CycleId,
  EventType
  COMMENT 'Appointment, Call',
  EventType_LOV
  COMMENT 'Local event types to be mapped to global values',
  RecordType
  COMMENT 'System column',
  RecordType_LOV
  COMMENT 'System column',
  Status
  COMMENT 'Active, Inactive',
  Status_LOV
  COMMENT 'Local event status to be mapped to the global values',
  EstimatedAttendance
  COMMENT 'Estimated attendance',
  ActualAttendance
  COMMENT 'Actual number of attendees at the event',
  EstimatedCost
  COMMENT 'Estimated Cost',
  ActualCost
  COMMENT 'Actual Cost of the event',
  SalesTerritoryId
  COMMENT 'Foreign Key to SalesTerritory',
  SalesRep
  COMMENT 'Legal Name of Pharmacy',
  Role
  COMMENT 'Role of team member',
  PartitionCode
"""
view_comment = """
    COMMENT 'The table pbi_views_med_eventteammember_fact contains data related to events and team members, including event details such as name, start and end dates, estimated and actual attendance, as well as costs. It also includes information on the country where the event took place, the channel through which it was organized, and the type of event (e.g., appointment or call). Additionally, the table stores identifiers for team members and the source system, along with status information and foreign keys for date tables. This data is crucial for tracking and analyzing the success and impact of various events organized by the business.'
"""
view_definition = f"""
select
    event.Country,
    'Medical' As Channel,
    eventteammember.EventTeamMemberId,
    eventteammember.EventTeamMemberSrcId,
    event.EventName,
    event.EventStartDate,
    event.EventStartDateKey,
    event.EventEndDate,
    event.EventEndDateKey,
    coalesce(
        cycleqry.CycleId,
        concat('Dummy_', event.Country)
    ) As CycleId,
    event.EventType,
    event.EventType_LOV,
    event.RecordType,
    event.RecordType_LOV,
    event.Status,
    event.Status_LOV,
    event.EstimatedAttendance,
    event.ActualAttendance,
    event.EstimatedCost,
    event.ActualCost,
    ut.SalesTerritoryId,
    --st.TerritoryName as Territory, sr.SalesRepHistoryId,
    eventteammember.Name as SalesRep,
    eventteammember.Role,
    eventteammember.PartitionCode
from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_eventteammember eventteammember
    join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_event event on eventteammember.EventId = event.EventId
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut on eventteammember.SalesRepId = ut.SalesRepId
    and event.EventStartDate between ut.StartDate
    and ut.EndDate
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr on ut.SalesRepId = sr.SalesRepId
    and event.EventStartDate between sr.StartDate
    and sr.EndDate
    left join (
        select
            plan.CyclePlanId,
            plan.SalesRepId,
            cycle.CycleId,
            cycle.StartDate,
            cycle.EndDate,
            cycle.Status
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycleplan plan
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycle cycle on plan.CycleId = cycle.CycleId
    ) cycleqry on sr.SalesRepId = cycleqry.SalesRepId
    and event.EventStartDate between cycleqry.StartDate
    and cycleqry.EndDate
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC # PHARMACY - DIMENSIONS

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_salesrep_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_salesrep_t"
columns_definition = """
SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
SalesRepIdNumHash,
SalesRepSrcId,
Country COMMENT '2 Digit ISO Country Code',
Source COMMENT 'Name of data source',
Channel COMMENT 'Distribution Channel, Pharmacy, Medical, ..',
Channel_LOV COMMENT 'Local channel for mapping to global values',
UserName,
DisplayName,
SalesRep, 
AreaManager,
SalesTeamName COMMENT 'Name of Sales Team',
SalesTeamName_LOV COMMENT 'Local Sales Team Name to be mapped to global values',
ManualTeamOverride,
SalesRepProfile COMMENT 'Sales Rep Profile',
lvl_1,
lvl_2,
lvl_3,
lvl_4,
lvl_5,
lvl_6,
lvl_7,
lvl_8,
SalesRepStatus,
SalesRepStatus_LOV,
SalesRep_Default_ForIT,
PartitionCode COMMENT 'Partition Code used to partition data in to files',
IsON_QA_PBI,
IsON_PROD_PBI
"""
view_comment = """
COMMENT 'The table pbi_views_salesrep_t in the sales_pharma_cockpit_gold schema contains data related to sales representatives, their profiles, teams, and hierarchy levels. It includes information such as sales rep IDs, country codes, data sources, distribution channels, and team names. This data is crucial for tracking sales performance, managing sales teams, and analyzing sales activities across different regions and channels. The table serves as a central repository for sales rep information and helps in making strategic decisions to optimize sales operations.'
"""
view_definition = f"""
WITH last_name as (
  select
    salesrepid,
    displayname,
    username,
    ManualTeamOverride,
    ROW_NUMBER() OVER (PARTITION BY salesrepid ORDER BY createddate desc) AS rownum
  from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2
  where
    displayname is not null
)
SELECT
  a.SalesRepId,
  xxhash64(a.SalesRepId) as SalesRepIdNumHash,
  a.SalesRepSrcId,
  a.Country,
  a.Source,
  a.Channel,
  a.Channel_LOV,
  coalesce(a.UserName, last_name.UserName) AS UserName,
  coalesce(a.DisplayName, last_name.displayname) AS DisplayName,
  CASE
    WHEN a.source = 'Newspage_PH' THEN hrch_newspage_ph.lvl_2_salesrep
    ELSE
      CASE
        WHEN
          a.country in ('AT', 'FR', 'NZ', 'PT', 'HU')
        THEN
          COALESCE(hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep)
        WHEN
          a.country in ('BE', 'IT', 'KR', 'AU', 'CH', 'ES', 'RO', 'US')
        THEN
          COALESCE(hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep)
        WHEN
          a.country in ('DK', 'EE', 'GB', 'LV', 'SA', 'DE')
        THEN
          COALESCE(hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep)
        WHEN
          a.country in ('PL')
        THEN
          COALESCE(hrch.lvl_5_salesrep, hrch_veeva.lvl_5_salesrep, hrch_newspage_ph.lvl_5_salesrep)
        WHEN
          a.country in ('GR')
        THEN
          COALESCE(hrch.lvl_7_salesrep, hrch_veeva.lvl_7_salesrep, hrch_newspage_ph.lvl_2_salesrep)
      END
  END AS SalesRep,
  CASE
    WHEN a.source = 'Newspage_PH' THEN hrch_newspage_ph.lvl_1_salesrep
    ELSE
      CASE
        WHEN
          a.country in ('HU', 'BE', 'AT', 'FR', 'NZ', 'PT', 'KR')
        THEN
          COALESCE(hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep)
        WHEN
          a.country in ('IT', 'AU', 'CH', 'ES', 'RO', 'US')
        THEN
          COALESCE(hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep)
        WHEN
          a.country in ('DK', 'EE', 'GB', 'LV', 'SA', 'DE')
        THEN
          COALESCE(hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep)
        WHEN
          a.country in ('LT', 'PL')
        THEN
          COALESCE(hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep)
        WHEN
          a.country in ('GR')
        THEN
          COALESCE(hrch.lvl_6_salesrep, hrch_veeva.lvl_6_salesrep, hrch_newspage_ph.lvl_1_salesrep)
      END
  END AS AreaManager,
  a.SalesTeamName,
  a.SalesTeamName_LOV,
  IF(
    a.DisplayName is null
    and last_name.displayname is not null,
    last_name.ManualTeamOverride,
    a.ManualTeamOverride
  ) as ManualTeamOverride,
  a.SalesRepProfile,
  COALESCE(
    hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep
  ) as lvl_1,
  COALESCE(
    hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep
  ) as lvl_2,
  COALESCE(
    hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep
  ) as lvl_3,
  COALESCE(
    hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep
  ) as lvl_4,
  COALESCE(
    hrch.lvl_5_salesrep, hrch_veeva.lvl_5_salesrep, hrch_newspage_ph.lvl_5_salesrep
  ) as lvl_5,
  COALESCE(
    hrch.lvl_6_salesrep, hrch_veeva.lvl_6_salesrep, hrch_newspage_ph.lvl_6_salesrep
  ) as lvl_6,
  COALESCE(
    hrch.lvl_7_salesrep, hrch_veeva.lvl_7_salesrep, hrch_newspage_ph.lvl_7_salesrep
  ) as lvl_7,
  COALESCE(
    hrch.lvl_8_salesrep, hrch_veeva.lvl_8_salesrep, hrch_newspage_ph.lvl_8_salesrep
  ) as lvl_8,
  IF(a.DisplayName is null, 'Inactive', a.SalesRepStatus) AS SalesRepStatus,
  IF(a.DisplayName is null, 'EmptyTerritoryNow', a.SalesRepStatus_LOV) AS SalesRepStatus_LOV,
  case
    when
      a.Country = 'IT'
    then
      case
        when
          COALESCE(
            hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep
          ) like '%(SV3)%'
        then
          1
        else 0
      end
    else 1
  end as SalesRep_Default_ForIT,
  a.PartitionCode,
  a.IsON_QA_PBI,
  a.IsON_PROD_PBI
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 a
    left join last_name using (SalesRepId) --hierarchy for salesrep is taken from salesrep_territory_hierarchy (cegedim)
    LEFT JOIN (
      SELECT DISTINCT
        salesrepid,
        lvl_1_salesrep,
        lvl_2_salesrep,
        lvl_3_salesrep,
        lvl_4_salesrep,
        lvl_5_salesrep,
        lvl_6_salesrep,
        lvl_7_salesrep,
        lvl_8_salesrep
      FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy
      WHERE
        salesrepid IS NOT null
    ) hrch
      ON a.salesrepid = hrch.salesrepid --hierarchy for salesrep is taken from salesrep_hierarchy_veeva (veeva)
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_veeva hrch_veeva
      ON a.salesrepid = hrch_veeva.salesrepid --hierarchy for salesrep is taken from salesrep_hierarchy_newspage_hp (newspage_ph)
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_newspage_ph hrch_newspage_ph
      ON a.salesrepid = hrch_newspage_ph.salesrepid
where
  coalesce(last_name.rownum, 1) = 1
  and a.islatest = 'true'
  and a.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_account_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_account_t"
columns_definition = """
AccountId COMMENT 'Unique identifier for the account',
AccountSrcId COMMENT 'Source-specific identifier for the account',
AccountIdNumHash COMMENT 'Hashed numeric representation of AccountId for optimization',
ExecAccountId COMMENT 'Execution account ID, related to transactions or operations',
ExecAccountSrcId COMMENT 'Source-specific identifier for the execution account',
ExecAccountIdNumHash COMMENT 'Hashed numeric representation of ExecAccountId for optimization',
Country COMMENT '2-digit ISO Country Code',
Source COMMENT 'Name of data source',
ExternalId1 COMMENT 'External system identifier 1',
ExternalId2 COMMENT 'External system identifier 2',
ExternalId3 COMMENT 'External system identifier 3',
ExternalId4 COMMENT 'External system identifier 4',
ExternalId5 COMMENT 'External system identifier 5',
ExternalId14 COMMENT 'External system identifier 14',
soldto COMMENT 'Sold-to party, derived from ExternalId2 or other source-specific fields',
Name COMMENT 'Account name, possibly prefixed with ExternalId2',
Classification COMMENT 'Category of the account, e.g., A, B, C, D, VIP',
Classification_LOV COMMENT 'Standardized classification from predefined values',
ClassificationWithOther COMMENT 'Groups all non-standard classifications under "OTHER"',
AccountType COMMENT 'Type of account, e.g., Hospital, Pharmacy',
AccountType_LOV COMMENT 'Predefined list of account types',
DegreeOfFreedom COMMENT 'Segmentation metric for the account',
DegreeOfFreedom_LOV COMMENT 'Standardized value for DegreeOfFreedom',
Status COMMENT 'Current account status, e.g., Active/Inactive',
Status_LOV COMMENT 'Standardized value for Status',
SAPPlanTo COMMENT 'SAP-related field, possibly indicating a plan or target',
ChainName COMMENT 'Name of the business chain, if applicable',
AddressLine1 COMMENT 'Primary street address',
AddressLine2 COMMENT 'Secondary street address',
City COMMENT 'City where the account is located',
PostalCode COMMENT 'Postal code for the address',
State COMMENT 'State or province of the account location',
StartDate COMMENT 'Start date of account validity in yyyyMMdd format',
EndDate COMMENT 'End date of account validity in yyyyMMdd format',
CountryClassificationLOV COMMENT 'Concatenated value of Country, Classification_LOV, and Classification',
region COMMENT 'Region derived from mart_region table using postal code and country',
Place COMMENT 'Concatenation of PostalCode and Country for lookup purposes',
CatalogueAttribute COMMENT 'Product catalog attribute linked to the account',
Channel COMMENT 'Distribution channel, e.g., Pharmacy, Medical',
IMSLandscape COMMENT 'IMS classification for the business',
LandscapeName COMMENT 'Name associated with IMSLandscape',
Mailing COMMENT 'Indicates if the account is included in mailing lists',
EmpID COMMENT 'Employee ID associated with the account',
DebitMandate COMMENT 'Indicates if a debit mandate exists for the account',
Wholesale COMMENT 'Indicates if the account operates as a wholesaler',
SampleTrack COMMENT 'Indicates if product samples are tracked',
CareService COMMENT 'Indicates if care services are provided',
ContractPY COMMENT 'Contract-related indicator for previous year',
ContractTY COMMENT 'Contract-related indicator for current year',
GoodsPurchase COMMENT 'Indicates if goods are purchased through the account',
OnlinePlatform COMMENT 'Indicates if the account operates an online platform',
CrdtLimitExceeded COMMENT 'Flag for credit limit exceedance',
TradeType COMMENT 'Type of trade associated with the account',
VisitFeedback COMMENT 'Indicates if visit feedback is recorded',
Subclassification COMMENT 'Additional categorization of the account',
LargePurchasingCoop COMMENT 'Indicates participation in a large purchasing cooperative',
SmallPurchasingCoop COMMENT 'Indicates participation in a small purchasing cooperative',
WholesaleCoop COMMENT 'Indicates participation in a wholesale cooperative',
MarketingCoop COMMENT 'Indicates participation in a marketing cooperative',
RegionalCoop COMMENT 'Indicates participation in a regional cooperative',
Apochannel COMMENT 'Indicates if the account is linked to an Automated Purchase Order channel',
AdvtShowcase COMMENT 'Indicates if advertising showcases are used',
CounterDisplay COMMENT 'Indicates if a counter display is available',
CoverageMethod COMMENT 'Method used to cover the market',
Banner COMMENT 'Indicates if the account is associated with a specific banner or brand',
ContractedCust COMMENT 'Indicates if the account is a contracted customer',
BuyingGroup COMMENT 'Indicates if the account belongs to a buying group',
ChainStoreType COMMENT 'Type of chain store classification',
LocalArea COMMENT 'Local area classification',
RBDistrict COMMENT 'Regional Business District classification',
EmailAddress COMMENT 'Contact email for the account',
OwnerName COMMENT 'Name of the account owner',
PhoneNumber COMMENT 'Contact phone number',
FaxNumber COMMENT 'Fax number for the account',
PartitionCode COMMENT 'Partition identifier, used for data sharding',
IsON_QA_PBI COMMENT 'Indicates if the account data is available in QA Power BI environment',
IsON_PROD_PBI COMMENT 'Indicates if the account data is available in Production Power BI environment'
"""
view_comment = """
COMMENT 'The table pbi_views_account_t in the sales_pharma_cockpit_gold schema contains essential information about customer accounts, including account IDs, country, source, external IDs, sold-to information, name, classification, and account type. This data is crucial for tracking and analyzing customer interactions, sales performance, and market segmentation within the pharmaceutical sales domain. The table serves as a central repository for customer account details, enabling effective customer relationship management and targeted marketing strategies based on account characteristics.'
"""
view_definition = f"""
SELECT
    AccountId,
    AccountSrcId,
    xxhash64(AccountId) as AccountIdNumHash,
    ExecAccountId,
    ExecAccountSrcId,
    xxhash64(ExecAccountId) as ExecAccountIdNumHash,
    a.Country,
    a.Source,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    ExternalId14 --ExternalId14
,
    IF(a.source = 'Newspage_PH', a.SoldTo, ExternalId2) AS soldto,
    IF( a.source = 'Newspage_PH', Name, '(' || Coalesce(ExternalId2, '') || ') ' || Name) AS Name,
    Classification,
    Classification_LOV,
    IF(Classification IN ('VIP', 'A', 'B', 'C', 'D'), Classification, 'OTHER') AS ClassificationWithOther,
    AccountType,
    AccountType_LOV,
    DegreeOfFreedom,
    DegreeOfFreedom_LOV,
    Status,
    Status_LOV,
    SAPPlanTo,
    ChainName,
    AddressLine1,
    AddressLine2,
    City,
    a.PostalCode,
    State,
    to_date(cast(StartDate as string), "yyyyMMdd") as StartDate,
    to_date(cast(EndDate as string), "yyyyMMdd") as EndDate,
    a.Country || UPPER(COALESCE(Classification_LOV, 'NULL')) || UPPER(Classification) AS CountryClassificationLOV,
    r.region,
    a.PostalCode || "," || a.Country as Place,
    a.CatalogueAttribute,
    a.Channel,
    a.IMSLandscape,
    a.LandscapeName,
    a.Mailing,
    a.EmpID,
    a.DebitMandate,
    a.Wholesale,
    a.SampleTrack,
    a.CareService,
    a.ContractPY,
    a.ContractTY,
    a.GoodsPurchase,
    a.OnlinePlatform,
    a.CrdtLimitExceeded,
    a.TradeType,
    a.VisitFeedback,
    a.Subclassification,
    a.LargePurchasingCoop,
    a.SmallPurchasingCoop,
    a.WholesaleCoop,
    a.MarketingCoop,
    a.RegionalCoop,
    a.Apochannel,
    a.AdvtShowcase,
    a.CounterDisplay,
    a.CoverageMethod,
    a.Banner,
    a.ContractedCust,
    a.BuyingGroup,
    a.ChainStoreType,
    a.LocalArea,
    a.RBDistrict,
    a.EmailAddress,
    a.OwnerName,
    a.PhoneNumber,
    a.FaxNumber,
    a.PartitionCode,
    a.IsON_QA_PBI,
    a.IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2 a
    LEFT JOIN (
        select
            postalcode,
            country,
            region
        from
            (
                select
                    distinct country,
                    postalcode,
                    region,
                    row_number() over (
                        partition by country,
                        postalcode
                        order by
                            postalcode
                    ) rn
                from
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_region
            ) q
        where
            rn = 1
    ) r ON a.postalcode = r.postalcode
    AND a.country = r.country
WHERE
    IsLatest = 'true'
    and a.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_calltype_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_calltype_t"
columns_definition = """
  callType 
  COMMENT 'Global list of call types such as Individual',
  calltype_LOV 
  COMMENT 'Local list of call types that need to be mapped to the global values',
  calltype_F2FvsOther
  COMMENT 'Classifies call types as either `Face to Face` or `Other` based on the original call type',
  CountryCodeCallTypeLOV
  COMMENT 'Concatenation of Country and calltype_LOV',
  Country 
  COMMENT '2 Digit ISO Country Code',
  PartitionCode 
  COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_calltype_t contains information on different call types used in the business, including global and local call types that are mapped to global values. It also includes country-specific data such as 2 digit ISO country codes. The table is partitioned using a partition code to organize data into files efficiently. Additionally, it indicates whether the data is related to QA or production environments through boolean flags.'
"""
view_definition = f"""
WITH call_type AS (
    SELECT
        callType,
        calltype_LOV,
        IF(callType = 'Face to Face', 'Face to Face', 'Other') AS calltype_F2FvsOther,
        country || calltype_LOV as CountryCodeCallTypeLOV,
        Country,
        PartitionCode,
        IsON_QA_PBI,
        IsON_PROD_PBI
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_call
    WHERE
        calldatekey >= year(current_date()) -2 || '0101'
        AND source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
        AND calltype_LOV is not null
    GROUP BY
        callType,
        calltype_LOV,
        IF(callType = 'Face to Face', 'Face to Face', 'Other'),
        country || calltype_LOV,
        Country,
        PartitionCode,
        IsON_QA_PBI,
        IsON_PROD_PBI
    UNION
    ALL
    SELECT
        'Unknown',
        'Unknown',
        'Other',
        'XXUnknown',
        'XX',
        '99XX',
        true,
        true
)
SELECT
    a.callType,
    a.calltype_LOV,
    a.calltype_F2FvsOther,
    a.CountryCodeCallTypeLOV,
    a.Country,
    a.PartitionCode,
    a.IsON_QA_PBI,
    a.IsON_PROD_PBI
FROM
    call_type a
    left join (
        select
            CountryCodeCallTypeLOV
        from
            call_type
        group by
            CountryCodeCallTypeLOV
        having
            count(*) > 1
    ) b on a.CountryCodeCallTypeLOV = b.CountryCodeCallTypeLOV
WHERE
    (
        (b.CountryCodeCallTypeLOV is null)
        or (
            b.CountryCodeCallTypeLOV is not null
            and a.CallType is not null
        )
    )
GROUP BY
    a.callType,
    a.calltype_LOV,
    a.calltype_F2FvsOther,
    a.CountryCodeCallTypeLOV,
    a.Country,
    a.PartitionCode,
    a.IsON_QA_PBI,
    a.IsON_PROD_PBI
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_classification_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_classification_t"
columns_definition = """
  Country,
  Segment COMMENT 'The market or business segment assigned to the account (e.g., A, B, C, D, E, VIP, UNCLASSIFIED).',
  Segment_LOV,
  Segment_UNCL,
  CountrySegmentationLOV,
  ClassificationWithOther COMMENT 'The account classification category, with non-standard classifications grouped under "OTHER".',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  Segment_Order COMMENT 'A numeric ranking assigned to segments, determining their hierarchy or priority.',
  ClassificationWithOther_Order COMMENT 'A numeric ranking assigned to classifications, ensuring sorting priority.',
  Segment_Default COMMENT 'Indicates whether this segment is the default classification for the given country (1 = Yes, 0 = No).',
  IsON_QA_PBI COMMENT 'Indicates if the record is available in the Quality Assurance (QA) Power BI environment (true = Yes, false = No).',
  IsON_PROD_PBI COMMENT 'Indicates if the record is available in the Production Power BI environment (true = Yes, false = No).'
"""
view_comment = """
COMMENT 'This view standardizes and categorizes account segmentation in pharmaceutical sales by mapping classifications (e.g., VIP, A, B, C, D) to structured segment codes. It ensures consistency by converting values to uppercase, grouping non-standard classifications as "OTHER," and generating ranking orders for hierarchy-based analysis. Country-specific rules define default segments. The view excludes obsolete sources and is primarily used for Power BI analytics, reporting, and business decision-making in sales operations.'
"""
view_definition = f"""
SELECT
  Country
  ,UPPER(Classification) AS Segment
  ,UPPER(COALESCE(Classification_LOV,'NULL')) AS Segment_LOV
  ,IF(UPPER(COALESCE(Classification,'NULL')) = 'UNCLASSIFIED', 'UNCL', UPPER(COALESCE(Classification,'NULL'))) AS Segment_UNCL
  ,Country||UPPER(COALESCE(Classification_LOV,'NULL'))||UPPER(Classification) AS CountryClassificationLOV
  ,IF(Classification IN ('VIP', 'A', 'B', 'C', 'D'), Classification, 'OTHER')  AS ClassificationWithOther
  ,PartitionCode
  ,CASE 
      WHEN UPPER(Classification) = 'VIP' THEN 1
      WHEN LENGTH(Classification) = 1 THEN ASCII(Classification)
      ELSE 999999
  END AS Segment_Order
  ,CASE 
    WHEN UPPER(Classification) = 'VIP' THEN 1
    WHEN Classification IN ('A', 'B', 'C', 'D') THEN ASCII(Classification)
    ELSE 999999
  END AS ClassificationWithOther_Order
  ,CASE 
    WHEN Country = 'DE' and UPPER(Classification) in ('VIP','A','B','C') THEN 1 
    WHEN Country <> 'DE'and UPPER(Classification) in ('VIP','A','B','C','D') THEN 1 
    ELSE 0
  END AS Segment_Default,
  IsON_QA_PBI,
  IsON_PROD_PBI
FROM 
  {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_account_2
WHERE 
  IsLatest = 'true'
  and source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
  and (Classification is not null or Classification_LOV is not null)
GROUP BY 
  Country
  ,UPPER(Classification)
  ,UPPER(COALESCE(Classification_LOV,'NULL'))
  ,IF(UPPER(COALESCE(Classification,'NULL')) = 'UNCLASSIFIED', 'UNCL', UPPER(COALESCE(Classification,'NULL')))
  ,Country||UPPER(COALESCE(Classification_LOV,'NULL'))||UPPER(Classification)
  ,IF(Classification IN ('VIP', 'A', 'B', 'C', 'D'), Classification, 'OTHER')
  ,PartitionCode
  ,CASE 
      WHEN UPPER(Classification) = 'VIP' THEN 1
      WHEN LENGTH(Classification) = 1 THEN ASCII(Classification)
      ELSE 999999
  END
  ,
  CASE 
    WHEN UPPER(Classification) = 'VIP' THEN 1
    WHEN Classification IN ('A', 'B', 'C', 'D') THEN ASCII(Classification)
    ELSE 999999
END
  ,CASE 
    WHEN Country = 'DE' and UPPER(Classification) in ('VIP','A','B','C') THEN 1 
    WHEN Country <> 'DE'and UPPER(Classification) in ('VIP','A','B','C','D') THEN 1 
    ELSE 0
  END
  ,IsON_QA_PBI
  ,IsON_PROD_PBI
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_cycle_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_cycle_t"
columns_definition = """
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  CycleName COMMENT 'Name given to the cycle ',
  Channel COMMENT 'Global list of distribution channels such as Modern Trade, Traditional Trade, Drug, Pharmacy, Medical',
  RouteType COMMENT 'Denoting route types such as O (Pharmacy Rep), T (Telesales), M (Merchandiser)',
  StartDate COMMENT '1st day of Cycle',
  EndDate COMMENT 'Last day of Cycle (Cycles should be consecutive)',
  Status COMMENT 'Active, Inactive',
  Country COMMENT '2 Digit ISO Country Code',
  Source COMMENT 'Source of Data',
  cyclename_ext,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  CycleIndex,
  LatestClosed,
  CyclePeriod,
  Latest2InYear,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
COMMENT 'The gold_views_cycle table tracks pharmaceutical sales cycles, storing details like CycleId, CycleName, RouteType, StartDate, EndDate, Status, Country, and Source. It includes partitioning and indexing (PartitionCode, CycleIndex) to organize cycles by country and source system. Filtering ensures only relevant cycles (Active, Completed) are considered, excluding those with "Detailing" in the name. The query identifies the latest closed cycle (LatestClosed) and the two most recent cycles per year (Latest2InYear). A hashed CycleIdNumHash is also generated for anonymization. This table is likely used for reporting and analytics in pharmaceutical sales tracking.'
"""
view_definition = f"""
SELECT
    CycleId,
    CycleIdNumHash,
    CycleName,
    Channel,
    RouteType,
    StartDate,
    EndDate,
    Status,
    Country,
    Source,
    cyclename_ext,
    PartitionCode,
    CycleIndex,
    LatestClosed,
    CyclePeriod,
    CASE
        WHEN CycleIndex >= MAX(CycleIndex) OVER (
            PARTITION BY country,
            case
                when source in ('Cegedim 46 File', 'Newspage_PH') then 'Newspage_PH'
                else source
            end,
            YEAR(StartDate)
            order by
                YEAR(StartDate)
        ) - 1 THEN 1
        ELSE 0
    END as Latest2InYear,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
(
        SELECT
            c.CycleId,
            xxhash64(c.CycleId) as CycleIdNumHash,
            c.CycleName,
            c.Channel,
            c.RouteType,
            c.StartDate,
            c.EndDate,
            c.Status,
            c.Country,
            c.Source,
            concat(
                '[',
                c.Country,
                '] ',
                c.CycleName,
                ' (',
                concat(
                    left(c.StartDate, 10),
                    ' - ',
                    left(c.EndDate, 10)
                ),
                ')'
            ) as cyclename_ext,
            PartitionCode,
            row_number() OVER(
                PARTITION BY c.country,
                IF(c.source in ('Cegedim 46 File', 'Newspage_PH'), 'Newspage_PH', c.source),
                YEAR(c.StartDate)
                order by
                    c.StartDate
            ) as CycleIndex,
            IF(ltst.latest_closed = 1, 1, 0) as LatestClosed,
            concat(
                left(c.StartDate, 10),
                ' - ',
                left(c.EndDate, 10)
            ) as CyclePeriod,
            c.IsON_QA_PBI,
            c.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycle c
            LEFT JOIN (
                SELECT
                    CycleId,
                    row_number() OVER(
                        PARTITION BY country,
                        IF(source in ('Cegedim 46 File', 'Newspage_PH'), 'Newspage_PH', source)
                        ORDER BY
                            StartDate desc
                    ) as latest_closed
                FROM
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_cycle
                WHERE
                    Status in ('Active', 'Completed')
                    AND Channel in ('Pharmacy', 'Both')
                    AND CycleName not like '%Detailing'
                    AND EndDate < current_timestamp
                    AND IsDeleted = False
            ) ltst ON c.CycleId = ltst.CycleId
        WHERE
            c.Status in ('Active', 'Completed')
            AND c.Channel in ('Pharmacy', 'Both')
            AND c.IsDeleted = False
            AND c.CycleName not like '%Detailing'
    )
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_product_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_product_t"
columns_definition = """
  ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
  ExecProductIdNumHash,
  ExternalId2 COMMENT 'Columns for external keys',
  Country COMMENT 'Country Code Used to Partition Data',
  Source COMMENT 'Source of Data',
  ProductDisplayName COMMENT 'Pharmacy, Pharmacy Chain, Surgery, â€¦',
  ProductDesc COMMENT 'Product description',
  ProductRBCode,
  UnitOfMeasure COMMENT 'Rep, Telesales',
  Brand COMMENT 'Legal Name of Pharmacy',
  Brand_LOV,
  SubBrand COMMENT 'Last Name of Person',
  SubBrand_LOV,
  HandheldDesc,
  ProductStatus COMMENT 'State / County where applicable',
  ProductStatus_LOV COMMENT 'Status of Product or SKU',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  isDisplay,
  isSample,
  ProductTypeCode,
  ProductTypeCode_LOV,
  ProductGroup,
  EANCode,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The pbi_views_product_t table contains essential information about pharmaceutical products, including product IDs, descriptions, brand details, and status. It also includes data on the country of origin, source of the product data, and the type of product. This table serves as a comprehensive repository for tracking and managing pharmaceutical products within different regions and sales channels. The data is partitioned based on country codes and partition codes for efficient data management and analysis.'
"""
view_definition = f"""
SELECT
    e.ExecProductId,
    xxhash64(e.ExecProductId) as ExecProductIdNumHash,
    e.ExternalId2 --ExternalId2
,
    e.Country,
    e.Source,
    e.ProductDisplayName,
    e.ProductDesc,
    e.ProductRBCode,
    e.UnitOfMeasure,
    e.Brand,
    e.Brand_LOV,
    e.SubBrand,
    e.SubBrand_LOV,
    e.HandheldDesc,
    e.ProductStatus,
    e.ProductStatus_LOV,
    e.PartitionCode,
    IF(e.isPrimaryDisplay = 1 or e.isSecondaryDisplay = 1, 1, 0) AS isDisplay,
    IF(e.ProductTypeCode = 'Sample' or e.SubBrand = 'Samples', 1, 0) isSample,
    e.ProductTypeCode,
    e.ProductTypeCode_LOV,
    e.ProductGroup,
    e.EANCode,
    e.IsON_QA_PBI,
    e.IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct as e
where
    e.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_CountryPartitions

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_CountryPartitions"
columns_definition = """
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  Country,
  CountryName
"""
view_comment = """
  COMMENT 'The table pbi_views_countrypartitions stores data related to partition codes, countries, and country names. This data is used to partition information into files for streamlined organization and retrieval. The partition codes help in categorizing and managing data effectively based on country-specific criteria. The table plays a significant role in structuring and optimizing data storage within the sales domain, specifically in the pharmaceutical sales cockpit.'
"""
view_definition = f"""
select
  distinct
    PartitionCode,
    CountryCode as Country,
    CountryName
from
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_country
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_dates

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_dates"
columns_definition = """
  DateKey 
  COMMENT 'YYYYMMDD format integerÂ ',
  Date,
  Year 
  COMMENT 'Year',
  YearMonth 
  COMMENT 'Year Month ie 202001',
  Month 
  COMMENT 'January, February, ...',
  MonthName,
  Quarter, 
  QuarterName,
  MTD 
  COMMENT 'Month to Date Calculation',
  YTD 
  COMMENT 'Year to date inclusion',
  DayOfMonth 
  COMMENT 'Extracts the day of the month from the date (1-31)',  
  FutureDate 
  COMMENT 'Indicates whether the date is in the future (TRUE/FALSE)',  
  WeekNum 
  COMMENT 'The week number of the year for the given date (1-53)',  
  WeekDayNumber 
  COMMENT 'Numeric representation of the weekday (Monday = 1, Sunday = 7)',  
  WeekDayName 
  COMMENT 'Three-letter abbreviation for the weekday (e.g., Mon, Tue, Wed)',  
  Workday 
  COMMENT 'Classifies the date as a "Working day" or "Weekend" based on the weekday'
"""
view_comment = """
  COMMENT 'The pbi_views_dates table in the sales_pharma_cockpit_gold schema contains date-related information crucial for sales analysis. It includes data such as date keys, years, months, quarters, and month-to-date calculations. This table enables tracking of sales performance over time, facilitating comparisons between different periods and aiding in identifying trends and patterns in sales data. The inclusion of year-to-date values allows for a comprehensive view of sales performance throughout the year. The table serves as a foundational element for time-based analysis and reporting within the sales domain.'
"""
view_definition = f"""
SELECT
  DateKey,
  Date,
  Year,
  YearMonth,
  Month,
  date_format(Date, "MMM") AS MonthName,
  Quarter,
  QuarterName,
  MTD,
  YTD,
  DAY(Date) AS DayOfMonth,
  IF(Date > CURRENT_DATE(), TRUE, FALSE) AS FutureDate,
  WEEKOFYEAR(Date) AS WeekNum,
  (WEEKDAY(Date) + 1) AS WeekDayNumber,
  DATE_FORMAT(Date, 'E') AS WeekDayName,
  IF(WEEKDAY(Date) BETWEEN 0 AND 4, 'Working day', 'Weekend') AS Workday
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_dates
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_salesterritory_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_salesterritory_t"
columns_definition = """
  SalesTerritoryId COMMENT 'Primary Key of Table',
  SalesTerritoryIdNumHash,
  SalesTerritorySrcId,
  TerritoryName COMMENT 'Territory Name',
  Description COMMENT 'Description',
  Country COMMENT '2 Digit ISO Country Code',
  Source COMMENT 'Name of data source',
  LatestSalesRep,
  LatestSalesRepWithoutTN,
  lvl_1_territory COMMENT 'Territory Name',
  lvl_2_territory,
  lvl_3_territory,
  lvl_4_territory,
  lvl_5_territory,
  lvl_6_territory,
  lvl_7_territory,
  lvl_8_territory,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_salesterritory_t in the trinity_prod_domain_sales schema contains information about sales territories, including territory names, descriptions, country codes, and data sources. It serves as a reference for sales representatives assigned to specific territories and includes partition codes for data organization. The table also indicates the hierarchy of territories and flags for different stages of development. This data is crucial for analyzing sales performance and optimizing sales strategies based on geographical regions.'
"""
view_definition = f"""
SELECT
    SalesTerritoryId,
    xxhash64(SalesTerritoryId) as SalesTerritoryIdNumHash,
    SalesTerritorySrcId,
    TerritoryName,
    Description,
    q.Country,
    q.Source,
    LatestSalesRep,
    LatestSalesRepWithoutTN,
    lvl_1_territory,
    lvl_2_territory,
    lvl_3_territory,
    lvl_4_territory,
    lvl_5_territory,
    lvl_6_territory,
    lvl_7_territory,
    lvl_8_territory,
    PartitionCode,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
    (
        SELECT
            s.SalesTerritoryId,
            s.SalesTerritorySrcId,
            s.TerritoryName,
            s.Description,
            s.Country,
            s.Source,
            concat(
                '[',
                coalesce(s.TerritoryName, ''),
                '] ',
                coalesce(sr.displayname, '')
            ) as LatestSalesRep,
            coalesce(sr.displayname, '') as LatestSalesRepWithoutTN,
            hrch.lvl_1_territory,
            hrch.lvl_2_territory,
            hrch.lvl_3_territory,
            hrch.lvl_4_territory,
            hrch.lvl_5_territory,
            hrch.lvl_6_territory,
            hrch.lvl_7_territory,
            hrch.lvl_8_territory,
            s.PartitionCode,
            ROW_NUMBER() OVER (
                PARTITION BY s.SalesTerritoryId
                ORDER BY
                    ut.EndDate DESC,
                    ut.StartDate DESC
            ) groupBySalesTerritory,
            s.IsON_QA_PBI,
            s.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 s
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON s.salesterritoryid = ut.salesterritoryid
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr ON sr.salesrepid = ut.salesrepid
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_knitted hrch ON s.SalesTerritoryId = hrch.SalesTerritoryId
        where
            territoryname is not null
            and (
                (
                    s.country = 'ES'
                    and s.Description like '%ES-HC-FARMACIA %'
                )
                or s.country != 'ES'
            ) -- spain specific condition
            and s.IsLatest = 'true'
            and ut.IsLatest = 'true'
            and sr.IsLatest = 'true' --and ut.EndDate >= date_format(current_date(), 'yMMdd')
            and s.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
        UNION
        SELECT
            --SalesTerritiores where there is no corresponding UserTerritories (SalesTerritory without SalesRep)
            s.SalesTerritoryId,
            s.SalesTerritorySrcId,
            s.TerritoryName,
            s.Description,
            s.Country,
            s.Source,
            concat('[', coalesce(s.TerritoryName, ''), '] ', '') as LatestSalesRep,
            '' as LatestSalesRepWithoutTN,
            hrch.lvl_1_territory,
            hrch.lvl_2_territory,
            hrch.lvl_3_territory,
            hrch.lvl_4_territory,
            hrch.lvl_5_territory,
            hrch.lvl_6_territory,
            hrch.lvl_7_territory,
            hrch.lvl_8_territory,
            s.PartitionCode,
            ROW_NUMBER() OVER (
                PARTITION BY s.SalesTerritoryId
                ORDER BY
                    ut.EndDate DESC,
                    ut.StartDate DESC
            ) groupBySalesTerritory,
            s.IsON_QA_PBI,
            s.IsON_PROD_PBI
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 s
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON s.salesterritoryid = ut.salesterritoryid
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_knitted hrch ON s.SalesTerritoryId = hrch.SalesTerritoryId
            JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc ON s.SalesTerritoryId = fc.SalesTerritoryId
        where
            territoryname is not null
            and (
                (
                    s.country = 'ES'
                    and s.Description like '%ES-HC-FARMACIA %'
                )
                or s.country != 'ES'
            ) -- spain specific condition
            and s.IsLatest = 'true'
            and ut.salesterritoryid is null
            and s.country in ('GR', 'IT')
            and s.source not in ('Veeva_IFCN_LATAM', 'Veeva_IFCN_NA')
    ) q
where
    groupBySalesTerritory = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_latestsalesterritory_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_latestsalesterritory_t"
columns_definition = """
  ExecAccountId COMMENT 'Foreign key to account table',
  ExecAccountIdNumHash,
  SalesTerritoryId COMMENT 'Primary Key of Table',
  SalesTerritoryIdNumHash,
  TerritoryName COMMENT 'Territory Name',
  Description COMMENT 'Description',
  Country COMMENT '2 Digit ISO Country Code',
  Source COMMENT 'Name of data source',
  LatestSalesRep,
  LatestSalesRepWithoutTN,
  lvl_1_territory COMMENT 'Territory Name',
  lvl_2_territory,
  lvl_3_territory,
  lvl_4_territory,
  lvl_5_territory,
  lvl_6_territory,
  lvl_7_territory,
  lvl_8_territory,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'This table provides a mapping between executive accounts and their respective sales territories. It helps track the latest sales representative assigned to each executive account within specific countries. The table is primarily used for sales analytics, territory management, and reporting purposes. It is derived by joining two sources: - gold_views_accountterritory_2: Contains the latest assigned sales territory for each executive account. - pbi_views_salesterritory_t: Provides detailed information about each sales territory. '
"""
view_definition = f"""
SELECT
    ExecAccountId,
    xxhash64(ExecAccountId) as ExecAccountIdNumHash,
    SalesTerritoryId,
    xxhash64(SalesTerritoryId) as SalesTerritoryIdNumHash,
    TerritoryName,
    Description,
    w.Country,
    w.Source,
    LatestSalesRep,
    LatestSalesRepWithoutTN,
    lvl_1_territory,
    lvl_2_territory,
    lvl_3_territory,
    lvl_4_territory,
    lvl_5_territory,
    lvl_6_territory,
    lvl_7_territory,
    lvl_8_territory,
    PartitionCode,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
    (
        SELECT
            a.ExecAccountId,
            a.SalesTerritorySrcId,
            b.*,
            row_number() over (
                partition by a.ExecAccountId
                order by
                    a.EndDate desc,
                    CASE
                        WHEN TerritoryName = lvl_8_territory THEN 8
                        WHEN TerritoryName = lvl_7_territory THEN 7
                        WHEN TerritoryName = lvl_6_territory THEN 6
                        WHEN TerritoryName = lvl_5_territory THEN 5
                        WHEN TerritoryName = lvl_4_territory THEN 4
                        WHEN TerritoryName = lvl_3_territory THEN 3
                        WHEN TerritoryName = lvl_2_territory THEN 2
                        WHEN TerritoryName = lvl_1_territory THEN 1
                    END desc
            ) as ROWMUM
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2 a
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_salesterritory_t b on a.SalesTerritoryId = b.SalesTerritoryId
        WHERE
            a.isLatest = 'true'
            and a.country in ('GR', 'IT', 'GB', 'DE')
    ) w
WHERE
    ROWMUM = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_presentation_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_presentation_t"
columns_definition = """
  presentationid COMMENT 'Foreign Key to Presentation Table',
  presentationidNumHash,
  presentationname COMMENT 'Presentation or Detailing Aid Name',
  Brand_LOV,
  Brand,
  source COMMENT 'Source System from which the record was acquired',
  country COMMENT '2 Digit ISO Country Code',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The pbi_views_presentation_t table contains data related to presentations or detailing aids used in sales activities. It includes information such as the presentation name, brand, country, and source system. The table also tracks whether the presentation is associated with a specific brand like Gaviscon and partitions the data using a partition code. Additionally, it indicates if the presentation is on quality assurance or production business intelligence systems.'
"""
view_definition = f"""
select
   pr.presentationid
  , xxhash64(pr.presentationid) as presentationidNumHash
  , pr.presentationname

  , pr.Brand_LOV
  , pr.Brand
  , pr.source
  , pr.country
  , pr.PartitionCode
  , pr.IsON_QA_PBI
  , pr.IsON_PROD_PBI 
  from {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_presentation pr
  where pr.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_distributor_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_distributor_t"
columns_definition = """
  DistributorId COMMENT 'Composite Key = Source + _ + ExecAccountSrcId',
  DistributorIdNumHash,
  Country COMMENT '2 Digit ISO Country Code',
  Source COMMENT 'Source of Data',
  DistributorName COMMENT 'Columns for external keys',
  WholeSalerId,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_distributor_t in the sales_pharma_cockpit_gold schema contains data related to distributors in the pharmaceutical sales domain. It includes information such as distributor IDs, country codes, source of data, and partition codes. The table serves as a key reference point for tracking distributor activities and relationships. Additionally, it indicates whether the distributor is on QA or production environments for business intelligence purposes.'
"""
view_definition = f"""
SELECT
    DistributorId,
    xxhash64(DistributorId) as DistributorIdNumHash,
    Country,
    Source,
    DistributorName,
    IF(Source = 'Cegedim 46 File', DistributorSrcId, NULL) AS WholeSalerId,
    PartitionCode,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_distributor
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_route_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_route_t"
columns_definition = """
  RouteId COMMENT 'Integer RouteId',
  RouteIdNumHash,
  RouteName,
  Source COMMENT 'Source of Data',
  Country,
  SalesRepId COMMENT 'Foreign Key to SalesRep',
  RouteType,
  RouteType_LOV,
  Channel,
  Channel_LOV,
  Status COMMENT 'Active, Inactive',
  Status_LOV,
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
  COMMENT 'The table pbi_views_route_t in the sales_pharma_cockpit_gold schema contains data related to routes used by sales representatives. It includes information such as route IDs, names, types, channels, and statuses. The data is partitioned using a partition code and also indicates whether the route is active or inactive. Additionally, it links to sales representatives through foreign keys and specifies if the route is on QA or production environments.'
"""
view_definition = f"""
SELECT
    r.RouteId,
    xxhash64(r.RouteId) as RouteIdNumHash,
    r.RouteName,
    r.Source,
    r.Country,
    r.SalesRepId,
    r.RouteType,
    r.RouteType_LOV,
    r.Channel,
    r.Channel_LOV,
    r.Status,
    r.Status_LOV,
    r.PartitionCode,
    r.IsON_QA_PBI,
    r.IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_route r
GROUP BY
    r.RouteId,
    xxhash64(r.RouteId),
    r.RouteName,
    r.Source,
    r.Country,
    r.SalesRepId,
    r.RouteType,
    r.RouteType_LOV,
    r.Channel,
    r.Channel_LOV,
    r.Status,
    r.Status_LOV,
    r.PartitionCode,
    r.IsON_QA_PBI,
    r.IsON_PROD_PBI
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC # PHARMACY - UNIVERSE

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_UNIVERSE_HISTORY_VEEVA

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_VEEVA"
columns_definition = """
salesrepid COMMENT 'Foreign Key to Salesrep or salesrephistory',
  SalesRepIdNumHash,
  displayname COMMENT 'Name for display in reports etc',
  SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
  SalesTerritoryIdNumHash,
  accountid,
  accountidNumHash,
  ExecAccountId,
  ExecAccountIdNumHash,
  classification,
  sapplanto,
  ExternalId14,
  Status,
  country COMMENT '2 Digit ISO Country Code',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  datekey,
  Date,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
COMMENT 'The table pbi_views_universe_history_veeva in the sales_pharma_cockpit_gold schema contains historical data related to sales representatives, sales territories, accounts, and account executives. It includes information such as display names for reporting, country codes, partition codes for data organization, and call IDs. This data is crucial for tracking sales performance, territory management, and account relationships within the pharmaceutical sales business. The table serves as a valuable resource for analyzing sales trends, evaluating efficiency, and making strategic decisions based on historical sales data.'
"""
view_definition = f"""
with dates AS (
    select
        distinct replace(left(startdate, 10), '-', '') as datekey,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    where
        replace(left(startdate, 10), '-', '') not like '%01'
    union
    all (
        select
            replace(left(date_add(Date, -1), 10), '-', '') as datekey,
            partitioncode
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_dates d
            cross join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions
        where
            datekey like '%01'
    )
),
srep_date as (
    select
        salesrepid,
        SalesRepSrcId,
        displayname --,salesreprole
,
        salesrepprofile,
        country,
        source,
        partitioncode,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        IsON_QA_PBI,
        IsON_PROD_PBI
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2
),
account_terr AS (
    SELECT
        execaccountid,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        salesterritoryid,
        partitioncode
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2
),
account_date as (
    select
        AccountId,
        execaccountid,
        sapplanto,
        ExternalId14,
        classification,
        country,
        source,
        partitioncode,
        Status as Status,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
),
uter_date(
    select
        a.SalesRepSrcId,
        a.SalesTerritoryId,
        a.country,
        a.source,
        a.partitioncode,
        coalesce(a.startdate, 0) as startdate,
        coalesce(a.enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
),
cycle_date AS (
    select
        cycleid,
        replace(left(startdate, 10), '-', '') as startdate,
        replace(left(enddate, 10), '-', '') as enddate,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    WHERE
        Channel = 'Pharmacy'
)
select
    srep_date.salesrepid,
    xxhash64(srep_date.salesrepid) as SalesRepIdNumHash,
    srep_date.displayname,
    uter_date.SalesTerritoryId,
    xxhash64(uter_date.salesterritoryid) as SalesTerritoryIdNumHash,
    account_date.accountid,
    xxhash64(account_date.accountid) as accountidNumHash,
    account_date.ExecAccountId,
    xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
    account_date.classification,
    -- to be removed
    account_date.sapplanto,
    account_date.ExternalId14,
    account_date.Status,
    srep_date.country,
    srep_date.partitioncode,
    cycle_date.CycleId,
    xxhash64(cycle_date.cycleid) as CycleIdNumHash,
    dates.datekey,
    TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') as Date,
    srep_date.IsON_QA_PBI,
    srep_date.IsON_PROD_PBI
from
    dates
    left join srep_date on dates.datekey between srep_date.startdate
    and srep_date.enddate
    and dates.partitioncode = srep_date.partitioncode
    left join uter_date on uter_date.salesrepsrcid = srep_date.salesrepsrcid
    and dates.partitioncode = uter_date.partitioncode
    and dates.datekey between uter_date.startdate
    and uter_date.enddate
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st on uter_date.SalesTerritoryId = st.SalesTerritoryId
    left join account_terr on st.SalesTerritoryId = account_terr.SalesTerritoryId
    and dates.datekey between account_terr.startdate
    and account_terr.enddate
    and dates.partitioncode = account_terr.partitioncode
    left join account_date on dates.datekey between account_date.startdate
    and account_date.enddate
    and dates.partitioncode = account_date.partitioncode
    and account_terr.execaccountid = account_date.execaccountid
    left join cycle_date on dates.datekey between cycle_date.startdate
    and cycle_date.enddate
    and dates.partitioncode = cycle_date.partitioncode
WHERE
    (
        (
            st.country = 'ES'
            and st.Description like '%ES-HC-FARMACIA %'
        )
        or st.country != 'ES'
    ) -- spain specific condition
    and srep_date.source = 'Veeva'
    and dates.datekey >= year(current_date()) -5 || '0101'
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_UNIVERSE_HISTORY_UNIVERSAL

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_UNIVERSAL"
columns_definition = """
  SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
  SalesRepIdNumHash,
  displayname COMMENT 'Name for display in reports etc',
  salesterritoryid COMMENT 'Foreign Key to SalesTerritory',
  SalesTerritoryIdNumHash,
  accountid,
  accountidNumHash,
  ExecAccountId,
  ExecAccountIdNumHash,
  classification,
  sapplanto,
  ExternalId14,
  Status,
  country COMMENT '2 Digit ISO Country Code',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  datekey,
  Date,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
    COMMENT 'The table pbi_views_universe_history_universal in the sales_pharma_cockpit_gold schema contains historical data related to sales representatives, sales territories, accounts, and executive accounts. It serves as a repository for information such as display names, classifications, country codes, and partition codes used for data organization. The table also includes details on call cycles, dates, and whether a record is related to a quality assurance process. This data is crucial for analyzing sales performance, tracking customer interactions, and monitoring the effectiveness of sales strategies.'
"""
view_definition = f"""
with dates AS (
    select
        distinct replace(left(startdate, 10), '-', '') as datekey,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    where
        replace(left(startdate, 10), '-', '') not like '%01'
    union
    all (
        select
            replace(left(date_add(Date, -1), 10), '-', '') as datekey,
            partitioncode
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_dates d
            cross join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions
        where
            datekey like '%01'
    )
),
srep_date as (
    select
        salesrepid,
        SalesRepSrcId,
        displayname,
        salesrepprofile,
        country,
        source,
        partitioncode,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        IsON_QA_PBI,
        IsON_PROD_PBI
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2
),
account_terr AS (
    SELECT
        execaccountid,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        salesterritoryid,
        partitioncode,
        CONCAT(Country, '_', SalesTerritorySrcId) as territoryname
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2
),
account_date as (
    select
        AccountId,
        execaccountid,
        sapplanto,
        ExternalId14,
        classification,
        country,
        source,
        partitioncode,
        Status as Status,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
),
uter_date(
    select
        a.SalesRepSrcId,
        a.SalesTerritoryId,
        a.country,
        a.source,
        a.partitioncode,
        coalesce(a.startdate, 0) as startdate,
        coalesce(a.enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b on a.SalesTerritoryId = b.SalesTerritoryId
        and b.isLatest = 'true'
),
cycle_date AS (
    select
        cycleid,
        replace(left(startdate, 10), '-', '') as startdate,
        replace(left(enddate, 10), '-', '') as enddate,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    WHERE
        Channel = 'Pharmacy'
)
SELECT
    COALESCE(rs.RelatedSalesRepId, q.salesrepid) AS SalesRepId --knitting change
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.salesrepid)) as SalesRepIdNumHash --knitting change
,
    q.displayname,
    COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid --knitting change 
,
    xxhash64(
        COALESCE(ut.salesterritoryid, q.SalesTerritoryId)
    ) as SalesTerritoryIdNumHash --knitting change         
,
    COALESCE(rc.relatedcustomerid, q.accountid) AS accountid --knitting change 
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash --knitting change
,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid --knitting change --disclaimer veeva!
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting change --disclaimer veeva!
,
    q.classification,
    q.sapplanto,
    q.ExternalId14,
    q.Status,
    q.country,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.CycleId,
    q.CycleIdNumHash,
    q.datekey,
    q.Date,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        select
            srep_date.SalesRepId,
            xxhash64(srep_date.salesrepid) as SalesRepIdNumHash,
            srep_date.displayname,
            uter_date.salesterritoryid,
            xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
            account_date.accountid,
            xxhash64(account_date.accountid) as accountidNumHash,
            account_date.ExecAccountId,
            xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
            account_date.classification,
            -- to be removed
            account_date.sapplanto,
            account_date.ExternalId14,
            account_date.Status,
            srep_date.country,
            srep_date.partitioncode,
            cycle_date.CycleId,
            xxhash64(cycle_date.CycleId) as CycleIdNumHash,
            dates.datekey,
            TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') AS Date,
            srep_date.IsON_QA_PBI,
            srep_date.IsON_PROD_PBI
        from
            dates
            left join srep_date on dates.datekey between srep_date.startdate
            and srep_date.enddate
            and dates.partitioncode = srep_date.partitioncode
            left join uter_date on uter_date.salesrepsrcid = srep_date.salesrepsrcid
            and dates.partitioncode = uter_date.partitioncode
            and dates.datekey between uter_date.startdate
            and uter_date.enddate
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st on uter_date.SalesTerritoryId = st.SalesTerritoryId
            left join account_terr on st.SalesTerritoryId = account_terr.SalesTerritoryId
            and dates.datekey between account_terr.startdate
            and account_terr.enddate
            and dates.partitioncode = account_terr.partitioncode
            left join account_date on dates.datekey between account_date.startdate
            and account_date.enddate
            and dates.partitioncode = account_date.partitioncode
            and account_terr.execaccountid = account_date.execaccountid
            left join cycle_date on dates.datekey between cycle_date.startdate
            and cycle_date.enddate
            and dates.partitioncode = cycle_date.partitioncode
        where
            srep_date.source = 'Universal'
            and dates.datekey >= year(current_date()) -5 || '0101'
    ) q
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid --and q.source != 'Veeva' --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid --and q.source != 'Veeva'  --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_UNIVERSE_HISTORY_CEGEDIM

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_CEGEDIM"
columns_definition = """
  SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
  SalesRepIdNumHash,
  displayname COMMENT 'Name for display in reports etc',
  SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
  SalesTerritoryIdNumHash,
  accountid,
  accountidNumHash,
  ExecAccountId,
  ExecAccountIdNumHash,
  classification,
  sapplanto,
  ExternalId14,
  Status,
  country COMMENT '2 Digit ISO Country Code',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  datekey, 
  Date,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
    COMMENT 'The table pbi_views_universe_history in the sales_pharma_cockpit_gold schema contains historical data related to sales representatives, sales territories, accounts, and executive accounts. It serves as a record of sales activities, classifications, and country information using ISO country codes. The table also includes data on partitions, call IDs, dates, and a flag indicating if the record is related to a quality assurance process. This data is crucial for analyzing sales performance, tracking account interactions, and monitoring sales territories over time.'
"""
view_definition = f"""
with dates AS (
    select
        distinct replace(left(startdate, 10), '-', '') as datekey,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    where
        replace(left(startdate, 10), '-', '') not like '%01'
    union
    all (
        select
            replace(left(date_add(Date, -1), 10), '-', '') as datekey,
            partitioncode
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_dates d
            cross join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions
        where
            datekey like '%01'
    )
),
srep_date as (
    select
        salesrepid,
        SalesRepSrcId,
        displayname,
        salesrepprofile,
        country,
        source,
        partitioncode,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        IsON_QA_PBI,
        IsON_PROD_PBI
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2
),
account_terr AS (
    SELECT
        execaccountid,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate,
        salesterritoryid,
        partitioncode,
        CONCAT(Country, '_', SalesTerritorySrcId) as territoryname
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2
),
account_date as (
    select
        AccountId,
        execaccountid,
        sapplanto,
        ExternalId14,
        classification,
        country,
        source,
        partitioncode,
        Status as Status,
        coalesce(startdate, 0) as startdate,
        coalesce(enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
),
uter_date(
    select
        a.SalesRepSrcId,
        a.SalesTerritoryId,
        a.country,
        a.source,
        a.partitioncode,
        coalesce(a.startdate, 0) as startdate,
        coalesce(a.enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b on a.SalesTerritoryId = b.SalesTerritoryId
        and b.isLatest = 'true'
),
cycle_date AS (
    select
        cycleid,
        replace(left(startdate, 10), '-', '') as startdate,
        replace(left(enddate, 10), '-', '') as enddate,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    WHERE
        Channel = 'Pharmacy'
)
SELECT
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting change
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting change
,
    q.displayname,
    COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid --knitting change 
,
    xxhash64(
        COALESCE(ut.salesterritoryid, q.SalesTerritoryId)
    ) as SalesTerritoryIdNumHash --knitting change    
,
    COALESCE(rc.relatedcustomerid, q.accountid) AS accountid --knitting change 
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash --knitting change
,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid --knitting change --disclaimer veeva!
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting change --disclaimer veeva!
,
    q.classification,
    q.sapplanto,
    q.ExternalId14,
    q.Status,
    q.country,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.CycleId,
    q.CycleIdNumHash,
    q.datekey,
    q.Date,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
FROM
    (
        select
            srep_date.SalesRepId,
            xxhash64(srep_date.SalesRepId) as SalesRepIdNumHash,
            srep_date.displayname,
            uter_date.SalesTerritoryId,
            xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
            account_date.accountid,
            xxhash64(account_date.accountid) as accountidNumHash,
            account_date.ExecAccountId,
            xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
            account_date.classification,
            -- to be removed
            account_date.sapplanto,
            account_date.ExternalId14,
            account_date.Status,
            srep_date.country,
            srep_date.partitioncode,
            cycle_date.CycleId,
            xxhash64(cycle_date.CycleId) as CycleIdNumHash,
            dates.datekey,
            TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') as Date,
            srep_date.IsON_QA_PBI,
            srep_date.IsON_PROD_PBI
        from
            dates
            left join srep_date on dates.datekey between srep_date.startdate
            and srep_date.enddate
            and dates.partitioncode = srep_date.partitioncode
            left join uter_date on uter_date.salesrepsrcid = srep_date.salesrepsrcid
            and dates.partitioncode = uter_date.partitioncode
            and dates.datekey between uter_date.startdate
            and uter_date.enddate
            left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st on uter_date.SalesTerritoryId = st.SalesTerritoryId
            left join account_terr on st.SalesTerritoryId = account_terr.SalesTerritoryId
            and dates.datekey between account_terr.startdate
            and account_terr.enddate
            and dates.partitioncode = account_terr.partitioncode
            left join account_date on dates.datekey between account_date.startdate
            and account_date.enddate
            and dates.partitioncode = account_date.partitioncode
            and account_terr.execaccountid = account_date.execaccountid
            left join cycle_date on dates.datekey between cycle_date.startdate
            and cycle_date.enddate
            and dates.partitioncode = cycle_date.partitioncode
        where
            srep_date.source = 'Cegedim 46 File'
            and (
                (
                    st.country = 'IT'
                    and st.TerritoryName like '%SV4%'
                )
                or st.country != 'IT'
            )
            and (
                (
                    st.country = 'NZ'
                    and srep_date.displayname is not null
                )
                or st.country != 'NZ'
            )
            and dates.datekey >= year(current_date()) -5 || '0101'
    ) q
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid --and q.source != 'Veeva' --not needed, as this view has only cegedim data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid --and q.source != 'Veeva'  --not needed, as this view has only cegedim data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_UNIVERSE_HISTORY_NEWSPAGE_HC

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_NEWSPAGE_HC"
columns_definition = """
  SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
  SalesRepIdNumHash,
  displayname COMMENT 'Name for display in reports etc',
  SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
  SalesTerritoryIdNumHash,
  accountid,
  accountidNumHash,
  ExecAccountId,
  ExecAccountIdNumHash,
  classification,
  sapplanto,
  ExternalId14,
  Status,
  country COMMENT '2 Digit ISO Country Code',
  PartitionCode COMMENT 'Partition Code used to partition data in to files',
  CycleId COMMENT 'Integer Call Id taken from CallSrcId',
  CycleIdNumHash,
  datekey,
  Date,
  IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
COMMENT 'This table appears to be a Sales Representative and Account Mapping Table used in a pharmaceutical sales data warehouse. It integrates data from multiple sources, primarily Newspage, to track the relationships between sales representatives, sales territories, accounts, cycles, and partitions. The table is designed to support reporting and analysis of sales performance, account management, and sales territory assignments.'
"""
view_definition = f"""
WITH dates AS (
    select
        distinct replace(left(startdate, 10), '-', '') as datekey,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    where
        replace(left(startdate, 10), '-', '') not like '%01'
    union
    all (
        select
            replace(left(date_add(Date, -1), 10), '-', '') as datekey,
            partitioncode
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_dates d
            cross join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions
        where
            datekey like '%01'
    )
),
srep_date AS (
    SELECT
        salesrepid,
        SalesRepSrcId,
        displayname,
        salesrepprofile,
        country,
        source,
        partitioncode,
        COALESCE(startdate, 0) AS startdate,
        COALESCE(enddate, 99999999) AS enddate,
        IsON_QA_PBI,
        IsON_PROD_PBI
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2
),
account_terr AS (
    SELECT
        execaccountid,
        COALESCE(startdate, 0) AS startdate,
        COALESCE(enddate, 99999999) AS enddate,
        salesterritoryid,
        partitioncode,
        CONCAT(Country, '_', SalesTerritorySrcId) AS territoryname
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2
),
account_date AS (
    SELECT
        AccountId,
        execaccountid,
        sapplanto,
        ExternalId14,
        classification,
        country,
        source,
        partitioncode,
        Status AS Status,
        COALESCE(startdate, 0) AS startdate,
        COALESCE(enddate, 99999999) AS enddate
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
),
uter_date(
    SELECT
        a.SalesRepSrcId,
        a.SalesTerritoryId,
        a.country,
        a.source,
        a.partitioncode,
        coalesce(a.startdate, 0) as startdate,
        coalesce(a.enddate, 99999999) as enddate
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
        left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b on a.SalesTerritoryId = b.SalesTerritoryId
        and b.isLatest = 'true'
),
cycle_date AS (
    select
        cycleid,
        replace(left(startdate, 10), '-', '') as startdate,
        replace(left(enddate, 10), '-', '') as enddate,
        partitioncode
    from
        { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_cycle_t
    WHERE
        Channel = 'Pharmacy'
)
select
    COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId --knitting change
,
    xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash --knitting change
,
    q.displayname,
    COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid --knitting change 
,
    xxhash64(
        COALESCE(ut.salesterritoryid, q.SalesTerritoryId)
    ) as SalesTerritoryIdNumHash --knitting change    
,
    COALESCE(rc.relatedcustomerid, q.accountid) AS accountid --knitting change 
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash --knitting change
,
    COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid --knitting change --disclaimer veeva!
,
    xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash --knitting change --disclaimer veeva!
,
    q.classification,
    q.sapplanto,
    q.ExternalId14,
    q.Status,
    q.country,
    COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode,
    q.CycleId,
    q.CycleIdNumHash,
    q.datekey,
    q.Date,
    q.IsON_QA_PBI,
    q.IsON_PROD_PBI
from
    (
        SELECT
            srep_date.SalesRepId,
            xxhash64(srep_date.SalesRepId) as SalesRepIdNumHash,
            srep_date.displayname,
            uter_date.SalesTerritoryId,
            xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
            account_date.accountid,
            xxhash64(account_date.accountid) as accountidNumHash,
            account_date.ExecAccountId,
            xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
            account_date.classification,
            -- to be removed
            account_date.sapplanto,
            account_date.ExternalId14,
            account_date.Status,
            srep_date.country,
            srep_date.partitioncode,
            cycle_date.CycleId,
            xxhash64(cycle_date.CycleId) as CycleIdNumHash,
            dates.datekey,
            TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') AS Date,
            srep_date.IsON_QA_PBI,
            srep_date.IsON_PROD_PBI
        FROM
            dates
            LEFT JOIN srep_date ON dates.datekey BETWEEN srep_date.startdate
            AND srep_date.enddate
            AND dates.partitioncode = srep_date.partitioncode
            LEFT JOIN uter_date ON uter_date.salesrepsrcid = srep_date.salesrepsrcid
            AND dates.partitioncode = uter_date.partitioncode
            AND dates.datekey BETWEEN uter_date.startdate
            AND uter_date.enddate
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 AS st ON uter_date.SalesTerritoryId = st.SalesTerritoryId
            LEFT JOIN account_terr ON st.SalesTerritoryId = account_terr.SalesTerritoryId
            AND dates.datekey BETWEEN account_terr.startdate
            AND account_terr.enddate
            AND dates.partitioncode = account_terr.partitioncode
            LEFT JOIN account_date ON dates.datekey BETWEEN account_date.startdate
            AND account_date.enddate
            AND dates.partitioncode = account_date.partitioncode
            AND account_terr.execaccountid = account_date.execaccountid
            LEFT JOIN cycle_date ON dates.datekey BETWEEN cycle_date.startdate
            and cycle_date.enddate
            AND dates.partitioncode = cycle_date.partitioncode
        WHERE
            srep_date.source in ('Newspage_HC', 'Newspage_PH')
            AND dates.datekey >= year(current_date()) -5 || '0101'
    ) q
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp ON q.partitioncode = rp.oldpartition
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedcustomer rc ON q.execaccountid = rc.customerid --and q.source != 'Veeva' --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid --and q.source != 'Veeva'  --not needed, as this view has only universal data
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut ON ut.salesrepid = rs.salesrepid
    and ut.IsLatest = 1
    and ut.IsCurrent = 1
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_UNIVERSE_HISTORY

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY"
columns_definition = """
  salesrepid COMMENT 'Foreign Key to Salesrep or salesrephistory', SalesRepIdNumHash, displayname
  COMMENT 'Name for display in reports etc', SalesTerritoryId
  COMMENT 'Foreign Key to SalesTerritory', SalesTerritoryIdNumHash, accountid, accountidNumHash,
  ExecAccountId, ExecAccountIdNumHash, classification, sapplanto, ExternalId14, Status, country
  COMMENT '2 Digit ISO Country Code', PartitionCode
  COMMENT 'Partition Code used to partition data in to files', CycleId
  COMMENT 'Integer Call Id taken from CallSrcId', CycleIdNumHash, datekey, Date, IsON_QA_PBI,
  IsON_PROD_PBI
"""
view_comment = """
COMMENT 'The table pbi_views_universe_history in the sales_pharma_cockpit_gold schema contains historical data related to sales representatives, sales territories, accounts, and executive accounts. It serves as a record of sales activities, classifications, and country information using ISO country codes. The table also includes data on partitions, call IDs, dates, and a flag indicating if the record is related to a quality assurance process. This data is crucial for analyzing sales performance, tracking account interactions, and monitoring sales territories over time.'
"""
view_definition = f"""
SELECT * FROM (
SELECT * FROM {SALES_CATALOG}.sales_pharma_cockpit_gold.pbi_views_universe_history_veeva
UNION
SELECT * FROM {SALES_CATALOG}.sales_pharma_cockpit_gold.pbi_views_universe_history_cegedim
UNION
SELECT * FROM {SALES_CATALOG}.sales_pharma_cockpit_gold.pbi_views_universe_history_universal
UNION
SELECT * FROM {SALES_CATALOG}.sales_pharma_cockpit_gold.pbi_views_universe_history_newspage_hc)
where accountid is not null
  --and datekey >= concat(cast(left(CURRENT_TIMESTAMP,4)-2 as int),'0101') -- january 1st two years ago as a earliest date so the universe doesn't swell too much
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC # To be Classified

# COMMAND ----------

# MAGIC %md
# MAGIC ## pbi_views_productdecomposition_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.pbi_views_productdecomposition_t"
columns_definition = """
  ProductCode, ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
  ExecProductIdNumHash, ChildProductCode, ChildExecProductId
  COMMENT 'Integer Product Id taken from ProductSrcId', ChildExecProductIdNumHash, Quantity,
  AllocPerc, ExternalId2 COMMENT 'Columns for external keys', ProductDisplayName
  COMMENT 'Pharmacy, Pharmacy Chain, Surgery, â€¦', ProductDesc, ProductRBCode
  COMMENT 'RB SKU Code', UnitOfMeasure COMMENT 'Rep, Telesales', Brand
  COMMENT 'Legal Name of Pharmacy', Brand_LOV, SubBrand COMMENT 'Last Name of Person', SubBrand_LOV,
  HandheldDesc, ProductStatus COMMENT 'State / County where applicable', ProductStatus_LOV
  COMMENT 'Status of Product or SKU', isDisplay, isSample, ProductTypeCode
  COMMENT 'VIP, A, B, C, D', ProductTypeCode_LOV COMMENT 'Product Type', ProductGroup
  COMMENT 'Active, Inactive', Country, Source COMMENT 'Raw Data Lake Filename', PartitionCode
"""
view_comment = """
    COMMENT 'This table contains data related to product decomposition within the sales pharma cockpit gold domain. It includes information such as product codes, executive product IDs, quantities, allocation percentages, external keys, product display names, descriptions, brand details, unit of measure, and product statuses. The data represents the breakdown of products, their relationships, and various attributes that are essential for sales and inventory management within the pharmaceutical industry.'
"""
view_definition = f"""
SELECT
    b.ProductCode,
    parent.ExecProductId,
    xxhash64(parent.ExecProductId) as ExecProductIdNumHash,
    b.ChildProductCode,
    child.ExecProductId as ChildExecProductId,
    xxhash64(child.ExecProductId) as ChildExecProductIdNumHash,
    b.Quantity,
    b.AllocPerc,
    child.ExternalId2,
    child.ProductDisplayName,
    child.ProductDesc,
    child.ProductRBCode,
    child.UnitOfMeasure,
    child.Brand,
    child.Brand_LOV,
    child.SubBrand,
    child.SubBrand_LOV,
    child.HandheldDesc,
    child.ProductStatus,
    child.ProductStatus_LOV,
    IF(child.isPrimaryDisplay = 1 or child.isSecondaryDisplay = 1, 1, 0) AS isDisplay,
    IF(child.ProductTypeCode = 'Sample' or child.SubBrand = 'Samples', 1, 0) AS isSample,
    child.ProductTypeCode,
    child.ProductTypeCode_LOV,
    child.ProductGroup,
    b.Country,
    b.Source,
    b.PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_bom b
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct parent on b.ProductCode = parent.ProductRBCode
    and b.PartitionCode = parent.PartitionCode
    left join { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_execproduct child on b.ChildProductCode = child.ProductRBCode
    and b.PartitionCode = child.PartitionCode
"""

# COMMAND ----------

create_view(view, view_definition, columns_definition, view_comment)

# COMMAND ----------

# MAGIC %md
# MAGIC ## vw_pbi_views_timeoff_t

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_pbi_views_timeoff_t"
view_definition = f"""
SELECT
    timeoffKey,
    SalesRepId,
    SalesRepIdNumHash,
    TimeOffDate,
    TimeOffDateKey,
    Country,
    Source,
    CycleId,
    CycleIdNumHash,
    ReasonCode,
    ReasonDesc,
    ReasonLocal,
    ReasonDesc_TimeOff,
    ReasonLocal_TimeOff,
    ReasonDesc_Holiday,
    ReasonLocal_Holiday,
    TimeOffDesc,
    TimeOffDuration,
    Comment,
    PartitionCode,
    IsON_QA_PBI,
    IsON_PROD_PBI
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.pbi_views_timeoff_t
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)
