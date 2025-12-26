# Databricks notebook source
# MAGIC %md
# MAGIC # Notebook to be deleted?

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t (
# MAGIC   callid COMMENT 'Primary Key for the Call, which is a composite key consisting of a code for the source + CallSrcId',
# MAGIC   CallIdNumHash,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Source System from which the record was acquired',
# MAGIC   calldatekey COMMENT 'The date in foreign key format YYYYMMDD, which relates to the dates table ',
# MAGIC   callDate,
# MAGIC   SalesRepId COMMENT 'Foreign key to the SalesRep Table, usually best to use UserTerritoryId relationship instead',
# MAGIC   SalesRepIdNumHash,
# MAGIC   callstatus COMMENT 'Global list of call statuses such as Planned, In Progress, Completed',
# MAGIC   callstatus_LOV COMMENT 'Local list of call statuses that need to be mapped to the global values',
# MAGIC   cycleid COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   eventtype COMMENT 'Global list of event types such as Appointment, Call',
# MAGIC   eventtype_LOV COMMENT 'Local list of event types that should be mapped to the global values',
# MAGIC   callduration,
# MAGIC   calltype COMMENT 'Global list of call types such as Individual',
# MAGIC   calltype_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   salesterritoryid COMMENT 'Foreign key to the SalesTerritory Table, usually best to use UserTerritoryId relationship instead',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   execaccountid COMMENT 'Key to ExecAccount',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   ExecAccountId_calldatekey,
# MAGIC   ExecAccountIdNumHash_calldatekey,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   AccountExternalId14NumHash_calldatekey,
# MAGIC   isdetailed,
# MAGIC   detailingtotalduration,
# MAGIC   order_count,
# MAGIC   VisitIsVisionStore,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661508497')
# MAGIC AS WITH duration_calls AS
# MAGIC             (
# MAGIC                      SELECT   callid,
# MAGIC                               sum(duration) AS duration
# MAGIC                      FROM     trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_keymessages
# MAGIC                      GROUP BY callid
# MAGIC             ),
# MAGIC             call_cycle AS
# MAGIC             (
# MAGIC                      SELECT cy.cycleid
# MAGIC                             , c.callid
# MAGIC                            -- , max(cy.datecreated)
# MAGIC                         from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_call as c
# MAGIC                         left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_dates as da
# MAGIC                             on c.calldatekey = da.datekey
# MAGIC                         left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy
# MAGIC                             on da.Date between cy.StartDate and cy.EndDate
# MAGIC                               and  case when (cy.Source = 'Newspage_PH' and c.Source = 'Cegedim 46 File') then 'Newspage_PH' else c.Source end = cy.source
# MAGIC                               and cy.country = c.country
# MAGIC                         where cy.Channel in ('Pharmacy', 'Both')
# MAGIC                         group by c.callid, cy.cycleid
# MAGIC             ),
# MAGIC             orders AS
# MAGIC             (
# MAGIC                       SELECT
# MAGIC                         callid, count(salesorderid) as order_count
# MAGIC                       FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesorder
# MAGIC                       where orderamountnet > 5
# MAGIC                       GROUP BY callid
# MAGIC             ),
# MAGIC              visionScore AS
# MAGIC             (
# MAGIC                       SELECT
# MAGIC                         v.callid, SUM(v.VisionScore) VisionScore
# MAGIC                       FROM
# MAGIC                         trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_visionstoreaudit v
# MAGIC                       where
# MAGIC                         v.auditdatekey >= year(current_date())-5||'0101'
# MAGIC                         and v.isDeleted = False
# MAGIC                       GROUP BY v.callid
# MAGIC             )
# MAGIC
# MAGIC
# MAGIC     SELECT DISTINCT c.callid,
# MAGIC                     xxhash64(c.callid) as CallIdNumHash,
# MAGIC                     c.country ,
# MAGIC                     c.Source ,
# MAGIC                     c.calldatekey ,
# MAGIC                     TO_TIMESTAMP(string(c.calldatekey), 'yyyyMMdd') AS callDate,
# MAGIC                     COALESCE(rs.RelatedSalesRepId, c.salesrepid) AS SalesRepId,                                            --knitting change
# MAGIC                     xxhash64(COALESCE(rs.RelatedSalesRepId, c.salesrepid)) as SalesRepIdNumHash,                           --knitting change
# MAGIC                     c.callstatus ,
# MAGIC                     c.callstatus_LOV ,
# MAGIC                     cc.cycleid ,
# MAGIC                     xxhash64(cc.cycleid) as CycleIdNumHash,
# MAGIC                     c.eventtype ,
# MAGIC                     c.eventtype_LOV,
# MAGIC                     if(c.callduration<0,null,c.callduration) as callduration ,
# MAGIC                     c.calltype ,
# MAGIC                     c.calltype_LOV,
# MAGIC                     CASE
# MAGIC                       WHEN c.Source = 'Newspage_PH' THEN c.salesterritoryid
# MAGIC                       ELSE COALESCE(ut.salesterritoryid, c.salesterritoryid)
# MAGIC                     END AS salesterritoryid,                                         --knitting change
# MAGIC                     CASE
# MAGIC                       WHEN c.Source = 'Newspage_PH' THEN xxhash64(c.salesterritoryid)
# MAGIC                       ELSE xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid))
# MAGIC                     END AS SalesTerritoryIdNumHash,
# MAGIC                     -- COALESCE(ut.salesterritoryid, c.salesterritoryid) AS salesterritoryid ,                                             --knitting change
# MAGIC                     -- xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid)) as SalesTerritoryIdNumHash,                --knitting change
# MAGIC                     COALESCE(rc.relatedcustomerid, a.accountid) AS accountid ,                                             --knitting change
# MAGIC                     xxhash64(COALESCE(rc.relatedcustomerid, a.accountid)) as accountidNumHash,                             --knitting change
# MAGIC                     COALESCE(rc.relatedcustomerid, c.execaccountid) AS execaccountid ,                                     --knitting change
# MAGIC                     xxhash64(COALESCE(rc.relatedcustomerid, c.execaccountid)) as ExecAccountIdNumHash,                     --knitting change
# MAGIC                     c.execaccountid||'_'||c.calldatekey as ExecAccountId_calldatekey,
# MAGIC                     xxhash64(c.execaccountid||'_'||c.calldatekey) as ExecAccountIdNumHash_calldatekey,
# MAGIC                     xxhash64(a.ExternalId14) as AccountExternalId14NumHash,
# MAGIC                     xxhash64(a.ExternalId14||'_'||c.calldatekey) as AccountExternalId14NumHash_calldatekey,
# MAGIC                     CASE
# MAGIC                        WHEN c.detailedproducts IS NOT NULL THEN 1
# MAGIC                        ELSE 0
# MAGIC                     END AS isdetailed ,
# MAGIC                     cast(ky.duration AS int) AS detailingtotalduration,
# MAGIC                     orders.order_count,
# MAGIC                     CASE WHEN c.country = 'GR' AND vs.VisionScore >= 70 THEN 1 ELSE 0 END AS VisitIsVisionStore,
# MAGIC                     COALESCE(rp.newPartition, c.PartitionCode) AS PartitionCode,                                            --knitting change
# MAGIC                     c.IsON_QA_PBI,
# MAGIC                     c.IsON_PROD_PBI
# MAGIC     FROM            trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_call      AS c
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 AS a
# MAGIC     ON              c.execaccountid = a.execaccountid
# MAGIC
# MAGIC 	LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              a.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              a.accountid = rc.customerid
# MAGIC     and a.source != 'Veeva' --04-21- strange situation, veeva has accountid different in call and account (same row in pbi.fact_call_t) so knitting wouldnt happen for veeva
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              c.SalesRepId = rs.salesrepid
# MAGIC     and c.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC
# MAGIC
# MAGIC     LEFT JOIN       orders
# MAGIC     ON              orders.callid = c.callid
# MAGIC     LEFT JOIN       call_cycle as cc
# MAGIC     ON              c.callid = cc.callid
# MAGIC     LEFT JOIN       duration_calls AS ky
# MAGIC     ON              ky.callid=c.callid
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2 s
# MAGIC     ON              c.SalesRepId = s.SalesRepId
# MAGIC     LEFT JOIN       visionScore vs
# MAGIC     ON              c.callid = vs.callid
# MAGIC WHERE s.IsLatest = 'true'
# MAGIC   AND a.IsLatest = 'true'
# MAGIC   AND c.calldatekey >= year(current_date())-5||'0101'
# MAGIC   AND c.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC   AND c.isDeleted = False

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesorderitem_t (
# MAGIC   salesrepid COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
# MAGIC   SalesRepIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   ExecAccountId COMMENT 'Foreign Key to Account Table',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   OrderDateKey COMMENT 'Foreign Key to Dates Table based on date order was taken',
# MAGIC   OrderDate,
# MAGIC   DeliveryDateKey COMMENT 'Foreign key to Dates Table',
# MAGIC   OrderType COMMENT 'Order Type',
# MAGIC   OrderType_LOV COMMENT 'Order Type',
# MAGIC   SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   WholesalerId COMMENT 'Unique Id of Record',
# MAGIC   WholesalerIdNumHash,
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Source System from which the record was acquired',
# MAGIC   SalesOrderId COMMENT 'Unique Id to record',
# MAGIC   SalesOrderIdNumHash,
# MAGIC   SalesOrderItemId COMMENT 'Unique Id to record',
# MAGIC   SalesOrderItemIdNumHash,
# MAGIC   SalesOrderHeaderId,
# MAGIC   Source_Country_OrderSrcIdNumHash,
# MAGIC   ExecProductId COMMENT 'Foreign key for ExecProduct Table',
# MAGIC   ExecProductIdNumHash,
# MAGIC   ExecProductChildId,
# MAGIC   ExecProductChildIdNumHash,
# MAGIC   DeliveryStatus_LOV COMMENT 'Local Delivery Status',
# MAGIC   DeliveryStatus COMMENT 'Global Delivery Status',
# MAGIC   OrderStatus_LOV,
# MAGIC   OrderStatus,
# MAGIC   ItemStatus_LOV COMMENT 'Local Delivery Status',
# MAGIC   ItemStatus COMMENT 'Global Delivery Status',
# MAGIC   Currency COMMENT 'Currency of the order',
# MAGIC   DeliverySrcId COMMENT 'Key for Data Supplier',
# MAGIC   DeliverySrcIdNumHash,
# MAGIC   OrderSrcId COMMENT 'Key for Data Supplier',
# MAGIC   ExternalDeliveryId COMMENT 'Key for External Data Supplier',
# MAGIC   ExternalOrderId COMMENT 'Key for External Data Supplier',
# MAGIC   CallType COMMENT 'Global list of call types such as Individual',
# MAGIC   CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   ItemAmountGross COMMENT 'SKU Level Gross Sales',
# MAGIC   ItemAmountDiscount COMMENT 'SKU Level Discount',
# MAGIC   ItemAmountNet COMMENT 'SKU Level Net Sales (Gross - Discount)',
# MAGIC   ItemQuantityOrdered COMMENT 'SKU Quantity Ordered',
# MAGIC   ItemQuantityDelivered COMMENT 'SKU Quantity Delivered',
# MAGIC   ItemQuantityFree COMMENT 'SKU Quantity Free',
# MAGIC   ItemQuantityOrdered_Child,
# MAGIC   ItemQuantityDelivered_Child,
# MAGIC   ItemQuantityFree_Child,
# MAGIC   Quantity_Child,
# MAGIC   ItemAmountGrossGBP,
# MAGIC   ItemAmountNetGBP,
# MAGIC   ItemAmountDiscountGBP,
# MAGIC   RankForQuantity,
# MAGIC   PaymentTerm,
# MAGIC   ActualDeliveryValueOrder,
# MAGIC   ActualDeliveryValueItem,
# MAGIC   ProductCatalogue,
# MAGIC   Pricelist,
# MAGIC   WholesalerAccountId,
# MAGIC   ItemDistributorStatus,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI COMMENT 'Does row is pushed to QA model',
# MAGIC   IsON_PROD_PBI COMMENT 'Does row is pushed to PROD model')
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1724073143')
# MAGIC AS WITH call_cycle AS
# MAGIC             (
# MAGIC                      SELECT cy.cycleid
# MAGIC                             , c.SalesOrderId
# MAGIC                            -- , max(cy.datecreated)
# MAGIC                         from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesorder as c
# MAGIC                         left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_dates as da
# MAGIC                             on c.OrderDateKey = da.datekey
# MAGIC                         left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy
# MAGIC                             on da.Date between cy.StartDate and cy.EndDate
# MAGIC                               and  case when (cy.Source = 'Newspage_PH' and c.Source = 'Cegedim 46 File') then 'Newspage_PH' else c.Source end = cy.source
# MAGIC                               and cy.country = c.country
# MAGIC                         where cy.Channel in ('Pharmacy', 'Both')
# MAGIC                         group by c.SalesOrderId, cy.cycleid
# MAGIC             )
# MAGIC select
# MAGIC      COALESCE(rs.RelatedSalesRepId, o.salesrepid) AS salesrepid                                                 --knitting
# MAGIC     , xxhash64(COALESCE(rs.RelatedSalesRepId, o.salesrepid)) as SalesRepIdNumHash                               --knitting
# MAGIC     , COALESCE(rc.relatedcustomerid, a.accountid) AS accountid                                                  --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, a.accountid)) as accountidNumHash                                 --knitting
# MAGIC     , COALESCE(rc.relatedcustomerid, o.execaccountid) AS execaccountid                                          --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, o.execaccountid)) as ExecAccountIdNumHash                         --knitting
# MAGIC     , xxhash64(a.ExternalId14) as AccountExternalId14NumHash
# MAGIC     , o.OrderDateKey
# MAGIC     , TO_TIMESTAMP(string(o.OrderDateKey), 'yyyyMMdd') AS OrderDate
# MAGIC     , o.DeliveryDateKey
# MAGIC     , o.OrderType
# MAGIC     , o.OrderType_LOV
# MAGIC     ,CASE
# MAGIC       WHEN o.Source = 'Newspage_PH' THEN o.salesterritoryid
# MAGIC       WHEN o.Source = 'Universal' AND o.Country = 'DE' THEN o.salesterritoryid
# MAGIC       ELSE COALESCE(ut.salesterritoryid, o.salesterritoryid)
# MAGIC     END AS salesterritoryid                                         --knitting change
# MAGIC     ,CASE
# MAGIC       WHEN o.Source = 'Newspage_PH' THEN xxhash64(o.salesterritoryid)
# MAGIC       WHEN o.Source = 'Universal' AND o.Country = 'DE' THEN xxhash64(o.salesterritoryid)
# MAGIC       ELSE xxhash64(COALESCE(ut.salesterritoryid, o.salesterritoryid))
# MAGIC     END AS SalesTerritoryIdNumHash
# MAGIC     -- , COALESCE(ut.salesterritoryid, o.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC     -- , xxhash64(COALESCE(ut.salesterritoryid, o.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC     , o.WholesalerId
# MAGIC     , xxhash64(o.WholesalerId) as WholesalerIdNumHash
# MAGIC     , cc.CycleId
# MAGIC     , xxhash64(cc.cycleid) as CycleIdNumHash
# MAGIC     ,o.Country
# MAGIC     ,o.Source
# MAGIC     ,i.SalesOrderId
# MAGIC     ,xxhash64(i.SalesOrderId) as SalesOrderIdNumHash
# MAGIC     ,i.SalesOrderItemId
# MAGIC     ,xxhash64(i.SalesOrderItemId) as SalesOrderItemIdNumHash
# MAGIC     ,o.SalesOrderHeaderId
# MAGIC     , xxhash64(concat(o.Source,"_", o.Country, "_", o.OrderSrcId)) AS Source_Country_OrderSrcIdNumHash
# MAGIC     , COALESCE(erp.relatedproductid, i.ExecProductId) AS ExecProductId                                             --knitting
# MAGIC     , xxhash64(COALESCE(erp.relatedproductid, i.ExecProductId)) as ExecProductIdNumHash                            --knitting
# MAGIC     , COALESCE(erpc.relatedproductid, pc.ExecProductId, erp.relatedproductid, i.ExecProductId) AS ExecProductChildId                                         --knitting
# MAGIC     , xxhash64(COALESCE(erpc.relatedproductid, pc.ExecProductId, erp.relatedproductid, i.ExecProductId)) AS ExecProductChildIdNumHash
# MAGIC     ,o.DeliveryStatus_LOV as DeliveryStatus_LOV
# MAGIC     ,o.DeliveryStatus as DeliveryStatus
# MAGIC     ,CASE WHEN o.Source IN('Universal', 'Newspage_PH') THEN o.OrderStatus_LOV ELSE i.OrderStatus_LOV END AS OrderStatus_LOV
# MAGIC     ,CASE WHEN o.Source IN('Universal', 'Newspage_PH') THEN o.OrderStatus ELSE i.OrderStatus END AS OrderStatus
# MAGIC     ,i.DeliveryStatus_LOV as ItemStatus_LOV
# MAGIC     ,i.DeliveryStatus as ItemStatus
# MAGIC     ,i.Currency
# MAGIC     ,o.DeliverySrcId
# MAGIC     ,xxhash64(o.DeliverySrcId) AS DeliverySrcIdNumHash
# MAGIC     ,o.OrderSrcId
# MAGIC     ,o.ExternalDeliveryId
# MAGIC     ,o.ExternalOrderId
# MAGIC     ,fc.CallType
# MAGIC     ,fc.CallType_LOV
# MAGIC     ,COALESCE(round(i.ItemAmountGross * b.AllocPerc/100.0,2), i.ItemAmountGross) AS ItemAmountGross  --i.ItemAmountGross
# MAGIC     ,COALESCE(round(i.ItemAmountDiscount * b.AllocPerc/100.0,2), i.ItemAmountDiscount) AS ItemAmountDiscount --i.ItemAmountDiscount
# MAGIC     ,COALESCE(round(i.ItemAmountNet * b.AllocPerc/100.0,2), i.ItemAmountNet) AS ItemAmountNet --i.ItemAmountNet
# MAGIC     ,i.ItemQuantityOrdered
# MAGIC     ,i.ItemQuantityDelivered
# MAGIC     ,i.ItemQuantityFree
# MAGIC     ,COALESCE(i.ItemQuantityOrdered * b.Quantity, i.ItemQuantityOrdered) AS ItemQuantityOrdered_Child
# MAGIC     ,COALESCE(i.ItemQuantityDelivered * b.Quantity, i.ItemQuantityDelivered) AS ItemQuantityDelivered_Child
# MAGIC     ,COALESCE(i.ItemQuantityFree * b.Quantity, i.ItemQuantityFree) AS ItemQuantityFree_Child
# MAGIC     ,COALESCE(b.Quantity, 1) AS Quantity_Child
# MAGIC     ,round(COALESCE(i.ItemAmountGross * b.AllocPerc/100.0, i.ItemAmountGross)*FiscalYearFullYear,2)  as ItemAmountGrossGBP
# MAGIC     ,round(COALESCE(i.ItemAmountNet * b.AllocPerc/100.0, i.ItemAmountNet)*FiscalYearFullYear,2) as ItemAmountNetGBP
# MAGIC     ,round(COALESCE(i.ItemAmountDiscount * b.AllocPerc/100.0, i.ItemAmountDiscount) *FiscalYearFullYear,2) as ItemAmountDiscountGBP
# MAGIC     ,row_number() over(PARTITION BY i.SalesOrderItemId ORDER BY i.ExecProductId) as RankForQuantity
# MAGIC     ,o.PaymentTerm
# MAGIC     ,o.ActualDeliveryValue AS ActualDeliveryValueOrder
# MAGIC     ,i.ActualDeliveryValue AS ActualDeliveryValueItem
# MAGIC     ,o.ProductCatalogue
# MAGIC     ,o.Pricelist
# MAGIC     ,o.WholesalerAccountId
# MAGIC     ,i.ItemDistributorStatus
# MAGIC     ,COALESCE(rp.newPartition, i.PartitionCode) AS PartitionCode,                                                     -- knitting add,
# MAGIC     i.IsON_QA_PBI,
# MAGIC     i.IsON_PROD_PBI
# MAGIC from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesorderitem as i
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesorder as o on o.salesorderid = i.salesorderid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = o.ExecAccountId
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              a.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              a.accountid = rc.customerid
# MAGIC     and a.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              o.SalesRepId = rs.salesrepid
# MAGIC     and o.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC     ON              i.ExecProductId = erp.productid
# MAGIC     and i.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1 AND NOT (o.Source = 'Universal' AND o.country = 'DE')
# MAGIC
# MAGIC
# MAGIC
# MAGIC left join call_cycle as cc
# MAGIC on cc.SalesOrderId = o.SalesOrderId
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on o.callid = fc.callid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_exchangerates
# MAGIC on i.Currency = FromCurrencyCode
# MAGIC and left(o.OrderDateKey,6) = YearMonth
# MAGIC and  ToCurrencyCode = 'GBP'
# MAGIC and ExchangeRateCode = 'CPY'
# MAGIC and ExchangeRateType = 'AVGRATE'
# MAGIC
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct p
# MAGIC on i.ExecProductId = p.ExecProductId
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_bom b
# MAGIC on p.ProductRBCode = b.ProductCode
# MAGIC and p.PartitionCode = b.PartitionCode
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct pc
# MAGIC on b.ChildProductCode = pc.ProductRBCode
# MAGIC and pc.PartitionCode = b.PartitionCode
# MAGIC
# MAGIC LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erpc
# MAGIC   ON              pc.ExecProductId = erpc.productid
# MAGIC   and pc.source != 'Veeva'
# MAGIC
# MAGIC where a.IsLatest = 'true'
# MAGIC   --and o.OrderDateKey >= year(current_date())-5||'0101'
# MAGIC   and o.isDeleted = False
# MAGIC   and i.isDeleted = False

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_distributionaudit_t (
# MAGIC   Country COMMENT 'Country Code Used to Partition Data',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   DateKey COMMENT 'Foreign Key to Dates Table',
# MAGIC   Date,
# MAGIC   ExecAccountId COMMENT 'Key to ExecAccount',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
# MAGIC   ExecProductIdNumHash,
# MAGIC   SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   CallType COMMENT 'Global list of call types such as Individual',
# MAGIC   CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   IsAudited COMMENT 'Was the SKU Audited',
# MAGIC   InStock COMMENT 'Is the SKU In Stock',
# MAGIC   IsMSL COMMENT 'Is the SKU a Must Stock List Item',
# MAGIC   MSLInStock COMMENT 'SKU is both In Stock and part of Must Stock List',
# MAGIC   MSLUnitsInStock,
# MAGIC   Facings,
# MAGIC   LocationName,
# MAGIC   LocationName_LOV,
# MAGIC   MSLType,
# MAGIC   Brand,
# MAGIC   Segment,
# MAGIC   HierarchyType,
# MAGIC   InStockQuantity,
# MAGIC   FacingQuantity,
# MAGIC   FacingCount,
# MAGIC   CategoryFacingCount,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425125')
# MAGIC AS WITH cycle AS
# MAGIC             (
# MAGIC                     SELECT
# MAGIC                         da.datekey
# MAGIC                         ,cy.cycleid
# MAGIC                         ,cy.country
# MAGIC                         ,cy.source
# MAGIC                      from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_dates as da
# MAGIC                       left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy
# MAGIC                           on da.Date between cy.StartDate and cy.EndDate
# MAGIC                      where cy.Channel in ('Pharmacy', 'Both')
# MAGIC             )
# MAGIC  SELECT
# MAGIC
# MAGIC
# MAGIC        d.Country
# MAGIC       ,d.Source
# MAGIC       ,d.ActivityDateKey as DateKey
# MAGIC 	    ,TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') AS Date
# MAGIC     --knitting start
# MAGIC     , COALESCE(rc.relatedcustomerid, d.execaccountid) AS ExecAccountId
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) as ExecAccountIdNumHash
# MAGIC     , xxhash64(a.ExternalId14) as AccountExternalId14NumHash
# MAGIC     , COALESCE(erp.relatedproductid, d.ExecProductId) AS ExecProductId
# MAGIC     , xxhash64(COALESCE(erp.relatedproductid, d.ExecProductId)) as ExecProductIdNumHash
# MAGIC
# MAGIC     , COALESCE(rs.RelatedSalesRepId, d.SalesRepId) AS SalesRepId
# MAGIC     , xxhash64(COALESCE(rs.RelatedSalesRepId, d.SalesRepId)) as SalesRepIdNumHash
# MAGIC
# MAGIC     ,CASE
# MAGIC       WHEN d.Source = 'Newspage_PH' THEN d.salesterritoryid
# MAGIC       ELSE COALESCE(ut.salesterritoryid, d.salesterritoryid)
# MAGIC     END AS salesterritoryid                                         --knitting change
# MAGIC     ,CASE
# MAGIC       WHEN d.Source = 'Newspage_PH' THEN xxhash64(d.salesterritoryid)
# MAGIC       ELSE xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid))
# MAGIC     END AS SalesTerritoryIdNumHash
# MAGIC
# MAGIC     -- , COALESCE(ut.salesterritoryid, d.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC     -- , xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC     --knitting end
# MAGIC
# MAGIC
# MAGIC       ,c.CycleId  --because callid is sometimes empty, we can't take this from join with call, so it's taken by joining to cycles and respective cycle for the datekey is taken
# MAGIC       ,xxhash64(c.CycleId) as CycleIdNumHash
# MAGIC       ,fc.CallType
# MAGIC       ,fc.CallType_LOV
# MAGIC       ,d.IsAudited
# MAGIC       ,d.InStock
# MAGIC       ,d.IsMSL
# MAGIC       ,d.MSLInStock
# MAGIC       ,d.MSLUnitsInStock
# MAGIC       ,cast(d.FacingsSimple as int) as Facings
# MAGIC       ,d.LocationName
# MAGIC       ,d.LocationName_LOV
# MAGIC       ,d.MSLType
# MAGIC       ,d.Brand
# MAGIC       ,d.Segment
# MAGIC       ,d.HierarchyType
# MAGIC       ,d.InStockQuantity
# MAGIC       ,d.FacingQuantity
# MAGIC       ,d.FacingCount
# MAGIC       ,d.CategoryFacingCount
# MAGIC       ,COALESCE(rp.newPartition, d.PartitionCode) AS PartitionCode --added knitting
# MAGIC       ,d.IsON_QA_PBI
# MAGIC       ,d.IsON_PROD_PBI
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_distributionaudit d
# MAGIC   left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
# MAGIC   left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = d.ExecAccountId
# MAGIC   left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct p
# MAGIC   on d.ExecProductId = p.ExecProductId
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              d.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC     ON              p.ExecProductId = erp.productid
# MAGIC     and d.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              d.execaccountid = rc.customerid
# MAGIC     and d.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              d.SalesRepId = rs.salesrepid
# MAGIC     and d.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC
# MAGIC   left join cycle c
# MAGIC     on d.ActivityDateKey = c.datekey
# MAGIC     and  case when (c.Source = 'Newspage_PH' and d.Source = 'Cegedim 46 File') then 'Newspage_PH' else d.Source end = c.source
# MAGIC     and d.country = c.country
# MAGIC
# MAGIC   WHERE d.SalesRepId is not null
# MAGIC    and coalesce(p.isPrimaryDisplay,false) <> true
# MAGIC    and coalesce(p.isSecondaryDisplay,false) <> true
# MAGIC    and d.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC    and d.isDeleted = False
# MAGIC    and a.IsLatest = 'true'
# MAGIC   and (d.country <> 'FR' OR (d.country = 'FR' AND d.Source = 'Newspage_PH'))
# MAGIC   union --France Universal and Softserve mix
# MAGIC select
# MAGIC      d.Country
# MAGIC     ,'Universal' as Source
# MAGIC     ,d.ActivityDateKey as DateKey
# MAGIC     , TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') AS Date
# MAGIC
# MAGIC     --knitting start
# MAGIC     , COALESCE(rc.relatedcustomerid, d.execaccountid) AS ExecAccountId
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, d.execaccountid)) as ExecAccountIdNumHash
# MAGIC     , xxhash64(a.ExternalId14) as AccountExternalId14NumHash
# MAGIC     , COALESCE(erp.relatedproductid, d.ExecProductId) AS ExecProductId
# MAGIC     , xxhash64(COALESCE(erp.relatedproductid, d.ExecProductId)) as ExecProductIdNumHash
# MAGIC     , COALESCE(rs.RelatedSalesRepId, d.SalesRepId) AS SalesRepId
# MAGIC     , xxhash64(COALESCE(rs.RelatedSalesRepId, d.SalesRepId)) as SalesRepIdNumHash
# MAGIC
# MAGIC     , COALESCE(ut.salesterritoryid, d.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC     , xxhash64(COALESCE(ut.salesterritoryid, d.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC     --knitting end
# MAGIC
# MAGIC
# MAGIC     ,c.CycleId  --because callid is sometimes empty, we can't take this from join with call, so it's taken by joining to cycles and respective cycle for the datekey is taken
# MAGIC     ,xxhash64(c.CycleId) as CycleIdNumHash
# MAGIC     ,null as CallType
# MAGIC     ,null as CallType_LOV
# MAGIC     , 1 as IsAudited
# MAGIC     ,d.InStock
# MAGIC     , ismsl
# MAGIC     ,case when  ismsl = 1 and d.InStock = 1  then 1 else 0 end MSLInStock
# MAGIC     ,d.Facings
# MAGIC     ,cast(d.Facings as int) as Facings
# MAGIC     ,null as LocationName
# MAGIC     ,null as LocationName_LOV
# MAGIC     ,null as MSLType
# MAGIC     ,null as Brand
# MAGIC     ,null as Segment
# MAGIC     ,null as HierarchyType
# MAGIC     ,null as InStockQuantity
# MAGIC     ,null as FacingQuantity
# MAGIC     ,null as FacingCount
# MAGIC     ,null as CategoryFacingCount
# MAGIC     ,COALESCE(rp.newPartition, '07FR') AS PartitionCode
# MAGIC     ,true AS IsON_QA_PBI
# MAGIC     ,true AS IsON_PROD_PBI
# MAGIC
# MAGIC from
# MAGIC trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_distribution d
# MAGIC left join cycle c
# MAGIC   on d.ActivityDateKey = c.datekey
# MAGIC  and 'Universal' = c.source
# MAGIC   and d.country = c.country
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC   ON              '07FR' = rp.oldpartition
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC   ON              d.ExecProductId = erp.productid
# MAGIC   and d.source != 'Veeva'
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC   ON              d.execaccountid = rc.customerid
# MAGIC   and d.source != 'Veeva'
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC   ON              d.SalesRepId = rs.salesrepid
# MAGIC   and d.source != 'Veeva'
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC   ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC   LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 as a ON a.execaccountid = d.ExecAccountId
# MAGIC
# MAGIC Where d.country = 'FR' AND d.source <> 'Newspage_PH'
# MAGIC  and d.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC  and a.IsLatest = 'true'

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_keymessages_t (
# MAGIC   DateKey COMMENT 'The date in foreign key format YYYYMMDD, which relates to the dates table ',
# MAGIC   Date,
# MAGIC   SalesRepId COMMENT 'Foreign key to the SalesRep Table, usually best to use UserTerritoryId relationship instead',
# MAGIC   SalesRepIdNumHash,
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   SalesterritoryId COMMENT 'Foreign key to the SalesTerritory Table, usually best to use UserTerritoryId relationship instead',
# MAGIC   SalesterritoryIdNumHash,
# MAGIC   KeyMessagesId COMMENT 'Unique Key for this record',
# MAGIC   KeyMessagesIdNumHash,
# MAGIC   TxnKey,
# MAGIC   AccountId,
# MAGIC   AccountIdNumHash,
# MAGIC   CallType COMMENT 'Global list of call types such as Individual',
# MAGIC   CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   ExecAccountId COMMENT 'Key to ExecAccount',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   CallId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CallIdNumHash,
# MAGIC   ExecAccountIdNumHash_calldatekey,
# MAGIC   AccountExternalId14NumHash_calldatekey,
# MAGIC   ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
# MAGIC   ExecProductIdNumHash,
# MAGIC   PresentationId COMMENT 'Foreign Key to Presentation Table',
# MAGIC   PresentationIdNumHash,
# MAGIC   KeyMessage COMMENT 'Key Message Delivered to HCP',
# MAGIC   Duration COMMENT 'Duration in seconds',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   Reaction COMMENT 'Positive or Negative Reaction to Message',
# MAGIC   Reaction_LOV COMMENT 'Positive or Negative Reaction to Message',
# MAGIC   Response1,
# MAGIC   Response2,
# MAGIC   Response3,
# MAGIC   Response4,
# MAGIC   Response5,
# MAGIC   Response6,
# MAGIC   PowerDetailing,
# MAGIC   DetailingType,
# MAGIC   AttendeePresence,
# MAGIC   AttendeeType COMMENT 'Type of attendee Account, HCP, â€¦',
# MAGIC   ContentID,
# MAGIC   ContentDesc,
# MAGIC   ContentType,
# MAGIC   KeyMessagesDetailsId COMMENT 'Unique Key for this record',
# MAGIC   KeyMessagesDetailsIdNumHash,
# MAGIC   PageReaction COMMENT 'Positive or Negative Reaction to Message',
# MAGIC   PageReaction_LOV COMMENT 'Positive or Negative Reaction to Message',
# MAGIC   PageReactionRemark,
# MAGIC   PageDuration COMMENT 'Duration in seconds',
# MAGIC   Country COMMENT 'Country Code Used to Partition Data',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   SourceTable,
# MAGIC   IsON_QA_PBI COMMENT 'Does row is pushed to QA model',
# MAGIC   IsON_PROD_PBI COMMENT 'Does row is pushed to PROD model')
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1722873179')
# MAGIC AS
# MAGIC (select
# MAGIC 	  COALESCE(c.calldatekey, date_format(k.calldate, 'yyyyMMdd')) as DateKey
# MAGIC     , TO_TIMESTAMP(string(COALESCE(c.calldatekey, date_format(k.calldate, 'yyyyMMdd'))), 'yyyyMMdd') AS Date
# MAGIC     , COALESCE(rs.RelatedSalesRepId, c.SalesRepId) AS SalesRepId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rs.RelatedSalesRepId, c.SalesRepId)) as SalesRepIdNumHash                    --knitting
# MAGIC     ,c.CycleId
# MAGIC     ,xxhash64(c.CycleId) as CycleIdNumHash
# MAGIC     ,CASE
# MAGIC       WHEN k.Source = 'Newspage_PH' THEN c.salesterritoryid
# MAGIC       WHEN k.Source = 'Universal' AND k.Country = 'DE' THEN acc.SalesTerritoryId
# MAGIC       ELSE COALESCE(ut.salesterritoryid, c.salesterritoryid)
# MAGIC     END AS salesterritoryid
# MAGIC     -- , COALESCE(ut.salesterritoryid, c.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC     ,CASE
# MAGIC       WHEN k.Source = 'Newspage_PH' THEN xxhash64(c.salesterritoryid)
# MAGIC       WHEN k.Source = 'Universal' AND k.Country = 'DE' THEN xxhash64(acc.SalesTerritoryId)
# MAGIC       ELSE xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid))
# MAGIC     END AS SalesTerritoryIdNumHash
# MAGIC     -- , xxhash64(COALESCE(ut.salesterritoryid, c.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC     ,k.KeyMessagesId
# MAGIC     ,xxhash64(k.KeyMessagesId) as KeyMessagesIdNumHash
# MAGIC     ,k.TxnKey
# MAGIC     , COALESCE(rc.relatedcustomerid, c.AccountId) AS AccountId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, c.AccountId)) as AccountIdNumHash                    --knitting
# MAGIC     ,c.CallType
# MAGIC     ,c.CallType_LOV
# MAGIC     , COALESCE(rc.relatedcustomerid, k.ExecAccountId) AS ExecAccountId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, k.ExecAccountId)) as ExecAccountIdNumHash                    --knitting
# MAGIC     , c.AccountExternalId14NumHash
# MAGIC     ,k.CallId
# MAGIC     ,xxhash64(k.CallId) as CallIdNumHash
# MAGIC     --,c.ExecAccountIdNumHash_calldatekey
# MAGIC     ,CASE WHEN k.source = 'Universal' then xxhash64(k.execaccountid||'_'||date_format(k.calldate, 'yyyyMMdd'))
# MAGIC          ELSE c.ExecAccountIdNumHash_calldatekey
# MAGIC           END AS ExecAccountIdNumHash_calldatekey
# MAGIC     ,c.AccountExternalId14NumHash_calldatekey
# MAGIC     , COALESCE(erp.relatedproductid, k.ExecProductId) AS ExecProductId                                     --knitting
# MAGIC     , xxhash64(COALESCE(erp.relatedproductid, k.ExecProductId)) as ExecProductIdNumHash                   --knitting
# MAGIC     ,k.PresentationId
# MAGIC     ,xxhash64(k.PresentationId) as PresentationIdNumHash
# MAGIC     ,k.KeyMessage
# MAGIC     ,k.Duration
# MAGIC     ,k.Source
# MAGIC     ,k.Reaction
# MAGIC     ,k.Reaction_LOV
# MAGIC     ,k.Response1
# MAGIC     ,k.Response2
# MAGIC     ,k.Response3
# MAGIC     ,k.Response4
# MAGIC     ,k.Response5
# MAGIC     ,k.Response6
# MAGIC     ,k.PowerDetailing
# MAGIC     ,k.DetailingType
# MAGIC     ,k.AttendeePresence
# MAGIC     ,k.AttendeeType
# MAGIC     ,k.ContentID
# MAGIC     ,k.ContentDesc
# MAGIC     ,k.ContentType
# MAGIC     ,kd.KeyMessagesDetailsId
# MAGIC     ,xxhash64(kd.KeyMessagesDetailsId) as KeyMessagesDetailsIdNumHash
# MAGIC     ,kd.PageReaction
# MAGIC     ,kd.PageReaction_LOV
# MAGIC     ,kd.PageReactionRemark
# MAGIC     ,kd.PageDuration
# MAGIC     ,k.Country
# MAGIC     ,COALESCE(rp.newPartition, k.PartitionCode) AS PartitionCode --knitting
# MAGIC     ,'KeyMessages' as SourceTable
# MAGIC     ,k.IsON_QA_PBI
# MAGIC     ,k.IsON_PROD_PBI
# MAGIC from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_keymessages k
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = k.CallId
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_keymessagesdetails kd
# MAGIC on k.KeyMessagesId = kd.KeyMessagesId
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC   ON              k.partitioncode = rp.oldpartition
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC   ON              k.ExecProductId = erp.productid
# MAGIC   and k.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC   ON              k.execaccountid = rc.customerid
# MAGIC   and k.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC   ON              c.SalesRepId = rs.salesrepid
# MAGIC   and k.source != 'Veeva'
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC   ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC
# MAGIC   LEFT JOIN (SELECT ExecAccountId, SalesTerritoryId, SalesTerritorySrcId, Country, Source, ROW_NUMBER() OVER(PARTITION BY ExecAccountId ORDER BY StartDate DESC, EndDate DESC) AS rn
# MAGIC               FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_accountterritoryhistory_2
# MAGIC               WHERE source = 'Universal' and country = 'DE') AS acc ON k.Country = acc.Country AND k.Source = acc.Source AND acc.ExecAccountId = COALESCE(rc.relatedcustomerid, k.ExecAccountId) AND acc.rn = 1
# MAGIC
# MAGIC
# MAGIC where
# MAGIC   --c.callstatus = 'Completed'
# MAGIC   ((c.calldatekey >= year(current_date())-5||'0101' and k.source != 'Universal')
# MAGIC   or
# MAGIC   (date_format(k.calldate, 'yyyyMMdd') >= year(current_date())-5||'0101' and k.source = 'Universal'))
# MAGIC   and k.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC   and k.isDeleted = False
# MAGIC )
# MAGIC UNION ALL
# MAGIC (select
# MAGIC      a.ActivityDateKey as DateKey
# MAGIC     , TO_TIMESTAMP(string(a.ActivityDateKey), 'yyyyMMdd') AS Date
# MAGIC     , COALESCE(rs.RelatedSalesRepId, a.SalesRepId) AS SalesRepId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rs.RelatedSalesRepId, a.SalesRepId)) as SalesRepIdNumHash                    --knitting
# MAGIC     ,c.CycleId
# MAGIC     ,xxhash64(c.CycleId) as CycleIdNumHash
# MAGIC     , COALESCE(ut.salesterritoryid, a.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC     , xxhash64(COALESCE(ut.salesterritoryid, a.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC     ,a.DetailingId as KeyMessagesId
# MAGIC     ,xxhash64(a.DetailingId) as KeyMessagesIdNumHash
# MAGIC     ,NULL as TxnKey
# MAGIC     , COALESCE(rc.relatedcustomerid, c.AccountId) AS AccountId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, c.AccountId)) as AccountIdNumHash                    --knitting
# MAGIC     ,c.CallType
# MAGIC     ,c.CallType_LOV
# MAGIC     , COALESCE(rc.relatedcustomerid, c.ExecAccountId) AS ExecAccountId                                     --knitting
# MAGIC     , xxhash64(COALESCE(rc.relatedcustomerid, c.ExecAccountId)) as ExecAccountIdNumHash                    --knitting
# MAGIC     , c.AccountExternalId14NumHash
# MAGIC     ,c.CallId
# MAGIC     ,xxhash64(c.CallId) as CallIdNumHash
# MAGIC     ,c.ExecAccountIdNumHash_calldatekey
# MAGIC     ,c.AccountExternalId14NumHash_calldatekey
# MAGIC     , COALESCE(erp.relatedproductid, a.ExecProductId) AS ExecProductId                                     --knitting
# MAGIC     , xxhash64(COALESCE(erp.relatedproductid, a.ExecProductId)) as ExecProductIdNumHash                   --knitting
# MAGIC     ,a.PresentationId
# MAGIC     ,xxhash64(a.PresentationId) as PresentationIdNumHash
# MAGIC     ,case when e.presentationname = 'QUICK DETAILING' or e.presentationname = 'POWER DETAILING'  then case when d.Brand is null  then d.ProductDisplayName else d.Brand end   else e.presentationname end as KeyMessage
# MAGIC     ,a.DetailingSeconds as Duration
# MAGIC     ,a.Source
# MAGIC     ,'No reaction' as Reaction
# MAGIC     ,'No reaction' as Reaction_LOV
# MAGIC     ,null as Response1
# MAGIC     ,null as Response2
# MAGIC     ,null as Response3
# MAGIC     ,null as Response4
# MAGIC     ,null as Response5
# MAGIC     ,null as Response6
# MAGIC     ,null as PowerDetailing
# MAGIC     ,null as DetailingType
# MAGIC     ,null as AttendeePresence
# MAGIC     ,null as AttendeeType
# MAGIC     ,null as ContentID
# MAGIC     ,null as ContentDesc
# MAGIC     ,null as ContentType
# MAGIC     ,null as KeyMessagesDetailsId
# MAGIC     ,null as KeyMessagesDetailsIdNumHash
# MAGIC     ,null as PageReaction
# MAGIC     ,null as PageReaction_LOV
# MAGIC     ,null as PageReactionRemark
# MAGIC     ,null as PageDuration
# MAGIC     ,a.Country
# MAGIC     ,COALESCE(rp.newPartition, p.PartitionCode) AS PartitionCode --knitting
# MAGIC     ,'Detailing' as SourceTable
# MAGIC     ,a.IsON_QA_PBI
# MAGIC     ,a.IsON_PROD_PBI
# MAGIC from  trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_detailing a
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_callattendee b on a.callattendeeid = b.callattendeeid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = b.parentcallid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct d on a.execproductid = d.execproductid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_presentation e on a.presentationid = e.presentationid
# MAGIC JOIN   trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions                                       AS p
# MAGIC    ON     p.partitioncolumn1 = a.country
# MAGIC    AND    p.partitioncolumn2 = a.source
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC   ON              a.partitioncode = rp.oldpartition
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC   ON              a.ExecProductId = erp.productid
# MAGIC   and a.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC   ON              c.execaccountid = rc.customerid
# MAGIC   and a.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC   ON              a.SalesRepId = rs.salesrepid
# MAGIC   and a.source != 'Veeva'
# MAGIC
# MAGIC   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC   ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC
# MAGIC
# MAGIC where -- c.callstatus in ('Completed') and
# MAGIC   a.source in ('Cegedim 46 File')
# MAGIC   and a.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC   and a.IsDeleted = False
# MAGIC   )

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace view trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesrep_daysoff_auto (
# MAGIC   salesrepid COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   salesrepsrcid COMMENT 'Salesrep sourcekey',
# MAGIC   date,
# MAGIC   datekey COMMENT 'Foreign key to Dates Table',
# MAGIC   isdayoff,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   source COMMENT 'Name of data source',
# MAGIC   reasondesc COMMENT 'Reason for time off territory, Annual Leave, Sick, …',
# MAGIC   reasonDesc_LOV COMMENT 'Local Reason for mapping to global values',
# MAGIC   timeoffduration,
# MAGIC   comment COMMENT 'User comment field',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1729521618')
# MAGIC AS select
# MAGIC   salesrepid,
# MAGIC   salesrepsrcid,
# MAGIC   date,
# MAGIC   datekey,
# MAGIC   isdayoff,
# MAGIC   country,
# MAGIC   source,
# MAGIC   reasondesc,
# MAGIC   reasonDesc_LOV,
# MAGIC   timeoffduration,
# MAGIC   comment,
# MAGIC   p.PartitionCode,
# MAGIC   p.IsON_QA_PBI,
# MAGIC   p.IsON_PROD_PBI
# MAGIC from
# MAGIC   (select
# MAGIC     s.salesrepid,
# MAGIC     s.salesrepsrcid,
# MAGIC     h.*
# MAGIC   from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2 s
# MAGIC   cross join
# MAGIC     (SELECT *, ROW_NUMBER() OVER (PARTITION BY Country, Source, datekey, isdayoff ORDER BY Country) AS rn FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_holidays) h
# MAGIC   where s.channel in ('Pharmacy', 'Both')
# MAGIC     and s.country = h.country
# MAGIC     and s.source = h.source
# MAGIC     and h.datekey between coalesce(s.startdate,0) and coalesce(s.enddate,99999999)
# MAGIC     and s.displayname is not null
# MAGIC     ) sh
# MAGIC   left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions p on p.PartitionColumn2 = sh.source and p.PartitionColumn1 = sh.country
# MAGIC   where sh.rn = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace view trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_timeoff_t (
# MAGIC   timeoffKey,
# MAGIC   SalesRepId,
# MAGIC   SalesRepIdNumHash,
# MAGIC   TimeOffDate COMMENT 'Date of Time Off Territory',
# MAGIC   TimeOffDateKey,
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Source System from which the record was acquired',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   ReasonCode COMMENT 'Reason for Off Territory ',
# MAGIC   ReasonDesc COMMENT 'Reason for Off Territory ',
# MAGIC   ReasonLocal COMMENT 'Reason for Off Territory ',
# MAGIC   ReasonDesc_TimeOff COMMENT 'Reason for Off Territory ',
# MAGIC   ReasonLocal_TimeOff COMMENT 'Reason for Off Territory ',
# MAGIC   ReasonDesc_Holiday,
# MAGIC   ReasonLocal_Holiday,
# MAGIC   TimeOffDesc COMMENT 'Description of Time Off Territory',
# MAGIC   TimeOffDuration COMMENT 'Duration of Time Off in 0.5 Days',
# MAGIC   Comment COMMENT 'Comment for time off activity',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1729613213')
# MAGIC AS WITH
# MAGIC   cycle AS
# MAGIC     (
# MAGIC       SELECT
# MAGIC         da.datekey
# MAGIC         ,cy.cycleid
# MAGIC         ,cy.country
# MAGIC         ,cy.source
# MAGIC       from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_dates as da
# MAGIC       left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t as cy
# MAGIC       on da.Date between cy.StartDate and cy.EndDate
# MAGIC       where cy.Channel in ('Pharmacy', 'Both')
# MAGIC     ),
# MAGIC   source_priority AS
# MAGIC     (SELECT stack(3, 'Newspage_PH', 1, 'Cegedim 46 File', 2, 'Universal', 3) AS (source, priority))
# MAGIC   -- ,gold_views_timeoffterritory_dedup AS
# MAGIC   --   (SELECT *, ROW_NUMBER() OVER (PARTITION BY SalesRepId, TimeOffDateKey ORDER BY TOTSrcId DESC) AS rn
# MAGIC   --   FROM gold_views.timeoffterritory)
# MAGIC
# MAGIC SELECT
# MAGIC   timeoffKey, SalesRepId, SalesRepIdNumHash, TimeOffDate, TimeOffDateKey, Country, Source, CycleId, CycleIdNumHash, ReasonCode, ReasonDesc, ReasonLocal, ReasonDesc_TimeOff, ReasonLocal_TimeOff, ReasonDesc_Holiday, ReasonLocal_Holiday, TimeOffDesc, TimeOffDuration, Comment, PartitionCode, IsON_QA_PBI, IsON_PROD_PBI
# MAGIC FROM (
# MAGIC SELECT
# MAGIC   q.SourcePriority
# MAGIC   ,q.timeoffKey
# MAGIC   ,COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                      --knitting
# MAGIC   ,xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                     --knitting
# MAGIC   ,q.TimeOffDate
# MAGIC   ,q.TimeOffDateKey
# MAGIC   ,q.Country
# MAGIC   ,q.Source
# MAGIC   ,c.CycleId
# MAGIC   ,xxhash64(c.CycleId) as CycleIdNumHash
# MAGIC   ,q.ReasonCode
# MAGIC   ,q.ReasonDesc
# MAGIC   ,q.ReasonLocal
# MAGIC   ,q.ReasonDesc_TimeOff
# MAGIC   ,q.ReasonLocal_TimeOff
# MAGIC   ,q.ReasonDesc_Holiday
# MAGIC   ,q.ReasonLocal_Holiday
# MAGIC   ,q.TimeOffDesc
# MAGIC   ,q.TimeOffDuration
# MAGIC   ,q.Comment
# MAGIC   ,q.PartitionCode
# MAGIC   ,q.IsON_QA_PBI
# MAGIC   ,q.IsON_PROD_PBI
# MAGIC   ,DENSE_RANK() OVER (PARTITION BY COALESCE(rs.RelatedSalesRepSrcId, q.SalesRepSrcId), q.TimeoffDateKey, q.Country ORDER BY q.SourcePriority) AS rn
# MAGIC FROM (
# MAGIC   SELECT
# MAGIC     xxhash64(t.totsrcid) AS timeoffKey
# MAGIC     ,t.SalesRepId
# MAGIC     ,t.SalesRepSrcId
# MAGIC     ,t.TimeOffDate
# MAGIC     ,t.TimeOffDateKey
# MAGIC     ,t.Country
# MAGIC     ,t.Source
# MAGIC     ,t.ReasonCode
# MAGIC     ,t.ReasonDesc
# MAGIC     ,t.ReasonDesc_LOV  as ReasonLocal
# MAGIC     ,t.ReasonDesc as ReasonDesc_TimeOff
# MAGIC     ,t.ReasonDesc_LOV as ReasonLocal_TimeOff
# MAGIC     ,null as ReasonDesc_Holiday
# MAGIC     ,null as ReasonLocal_Holiday
# MAGIC     ,t.TimeOffDesc
# MAGIC     ,t.TimeOffDuration
# MAGIC     ,t.Comment
# MAGIC     ,t.PartitionCode
# MAGIC     ,p.IsON_QA_PBI
# MAGIC     ,p.IsON_PROD_PBI
# MAGIC     ,1 AS SourcePriority
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_timeoffterritory t
# MAGIC   LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions p ON p.PartitionColumn2 = t.source and p.PartitionColumn1 = t.country
# MAGIC   WHERE t.IsDeleted = False AND (t.Status is null or t.Status in ('Approved', 'Pending','In Progress')) AND t.TimeOffDateKey >= year(current_date())-5||'0101' --AND t.rn = 1
# MAGIC       UNION
# MAGIC   SELECT
# MAGIC     null AS timeoffKey
# MAGIC     ,h.SalesRepId
# MAGIC     ,h.SalesRepSrcId
# MAGIC     ,h.date as TimeOffDate
# MAGIC     ,h.datekey as TimeOffDateKey
# MAGIC     ,h.Country
# MAGIC     ,h.Source
# MAGIC     ,null as ReasonCode
# MAGIC     ,h.ReasonDesc
# MAGIC     ,h.ReasonDesc_LOV as ReasonLocal
# MAGIC     ,null as ReasonDesc_TimeOff
# MAGIC     ,null as ReasonLocal_TimeOff
# MAGIC     ,h.ReasonDesc as ReasonDesc_Holiday
# MAGIC     ,h.ReasonDesc_LOV as ReasonLocal_Holiday
# MAGIC     ,null as TimeOffDesc
# MAGIC     ,h.TimeOffDuration as TimeOffDuration
# MAGIC     ,h.Comment
# MAGIC     ,h.PartitionCode
# MAGIC     ,h.IsON_QA_PBI
# MAGIC     ,h.IsON_PROD_PBI
# MAGIC     ,2 AS SourcePriority
# MAGIC   FROM
# MAGIC   (SELECT hin.*, CASE WHEN sp.priority IS NULL THEN 4 ELSE (ROW_NUMBER() OVER (PARTITION BY COALESCE(rs.RelatedSalesRepSrcId, hin.SalesRepSrcId), hin.datekey, hin.country ORDER BY sp.priority)) END AS rn
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesrep_daysoff_auto hin
# MAGIC   LEFT JOIN source_priority sp ON hin.source = sp.source
# MAGIC   LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs ON hin.SalesRepId = rs.salesrepid and hin.source != 'Veeva') h
# MAGIC   LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_timeoffterritory t ON t.SalesRepId = h.SalesRepId AND h.datekey = t.TimeOffDateKey AND t.IsDeleted = False --AND t.rn = 1
# MAGIC   WHERE h.rn = 1 AND t.SalesRepId IS NULL AND h.datekey >= year(current_date())-5||'0101') q
# MAGIC LEFT JOIN cycle c ON q.TimeOffDateKey = c.datekey AND (CASE WHEN q.Source = 'Cegedim 46 File' THEN 'Newspage_PH' ELSE q.Source END) = c.source AND q.Country = c.country
# MAGIC LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs ON q.SalesRepId = rs.salesrepid and q.source != 'Veeva')
# MAGIC WHERE rn = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_displayaudit_t (
# MAGIC   Country COMMENT 'Country Code Used to Partition Data',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   DateKey COMMENT 'Foreign Key to Dates Table',
# MAGIC   Date,
# MAGIC   ExecAccountId COMMENT 'Foreign Key to Account Table',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
# MAGIC   ExecProductIdNumHash,
# MAGIC   SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   CallType COMMENT 'Global list of call types such as Individual',
# MAGIC   CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   IsPrimaryDisplay,
# MAGIC   IsSecondaryDisplay,
# MAGIC   PDBrandBlock,
# MAGIC   PDEyeLevel,
# MAGIC   PDOptionalFieldA,
# MAGIC   PDShelfTray,
# MAGIC   PDWithinCategory,
# MAGIC   SDCTU,
# MAGIC   SDFSDU,
# MAGIC   SDOptionalFieldA,
# MAGIC   SDOptionalFieldB,
# MAGIC   SDShelfHang,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425194')
# MAGIC AS
# MAGIC
# MAGIC SELECT q.Country
# MAGIC        , q.Source
# MAGIC        , q.DateKey
# MAGIC        , q.Date
# MAGIC        , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId                                       --knitting
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash               --knitting
# MAGIC        , AccountExternalId14NumHash
# MAGIC        , COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId                                       --knitting
# MAGIC        , xxhash64(COALESCE(erp.relatedproductid, q.ExecProductId)) as ExecProductIdNumHash               --knitting
# MAGIC        , COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS salesrepid                                             --knitting
# MAGIC        , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                     --knitting
# MAGIC       ,CASE
# MAGIC         WHEN q.Source = 'Newspage_PH' THEN q.salesterritoryid
# MAGIC         ELSE COALESCE(ut.salesterritoryid, q.salesterritoryid)
# MAGIC       END AS salesterritoryid                                         --knitting change
# MAGIC       ,CASE
# MAGIC         WHEN q.Source = 'Newspage_PH' THEN xxhash64(q.salesterritoryid)
# MAGIC         ELSE xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid))
# MAGIC       END AS SalesTerritoryIdNumHash
# MAGIC       --  , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC       --  , xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC        , q.CycleId
# MAGIC        , q.CycleIdNumHash
# MAGIC        , q.CallType
# MAGIC        , q.CallType_LOV
# MAGIC        , q.IsPrimaryDisplay
# MAGIC        , q.IsSecondaryDisplay
# MAGIC        , q.PDBrandBlock
# MAGIC        , q.PDEyeLevel
# MAGIC        , q.PDOptionalFieldA
# MAGIC        , q.PDShelfTray
# MAGIC        , q.PDWithinCategory
# MAGIC        , q.SDCTU
# MAGIC        , q.SDFSDU
# MAGIC        , q.SDOptionalFieldA
# MAGIC        , q.SDOptionalFieldB
# MAGIC        , q.SDShelfHang
# MAGIC        , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC        , q.IsON_QA_PBI
# MAGIC        , q.IsON_PROD_PBI
# MAGIC   FROM
# MAGIC        (
# MAGIC SELECT
# MAGIC      d.Country
# MAGIC     ,d.Source
# MAGIC     ,d.ActivityDateKey as DateKey
# MAGIC     ,TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') as Date
# MAGIC     ,d.ExecAccountId
# MAGIC     ,xxhash64(d.ExecAccountId) as ExecAccountIdNumHash
# MAGIC     ,d.ExecProductId
# MAGIC     ,xxhash64(d.ExecProductId) as ExecProductIdNumHash
# MAGIC     ,fc.AccountExternalId14NumHash as AccountExternalId14NumHash
# MAGIC     ,d.SalesRepId
# MAGIC     ,xxhash64(d.SalesRepId) as SalesRepIdNumHash
# MAGIC     ,d.SalesTerritoryId
# MAGIC     ,xxhash64(d.SalesTerritoryId) as SalesTerritoryIdNumHash
# MAGIC     ,fc.CycleId
# MAGIC     ,xxhash64(fc.CycleId) as CycleIdNumHash
# MAGIC     ,fc.CallType
# MAGIC     ,fc.CallType_LOV
# MAGIC
# MAGIC 	,MAX(CASE WHEN d.PDBrandBlock + d.PDEyeLevel + d.PDOptionalFieldA + d.PDShelfTray + d.PDWithinCategory > 0 THEN 1 ELSE 0 END) AS IsPrimaryDisplay
# MAGIC     ,MAX(CASE WHEN d.SDCTU + d.SDFSDU + d.SDOptionalFieldA + d.SDOptionalFieldB + d.SDShelfHang > 0 THEN 1 ELSE 0 END) AS IsSecondaryDisplay
# MAGIC     ,MAX(d.PDBrandBlock) AS PDBrandBlock
# MAGIC     ,MAX(d.PDEyeLevel) AS PDEyeLevel
# MAGIC     ,MAX(d.PDOptionalFieldA) AS PDOptionalFieldA
# MAGIC     ,MAX(d.PDShelfTray) AS PDShelfTray
# MAGIC     ,MAX(d.PDWithinCategory) AS PDWithinCategory
# MAGIC     ,MAX(d.SDCTU) AS SDCTU
# MAGIC     ,MAX(d.SDFSDU) AS SDFSDU
# MAGIC     ,MAX(d.SDOptionalFieldA) AS SDOptionalFieldA
# MAGIC     ,MAX(d.SDOptionalFieldB) AS SDOptionalFieldB
# MAGIC     ,MAX(d.SDShelfHang) AS SDShelfHang
# MAGIC
# MAGIC     ,d.PartitionCode
# MAGIC     ,d.IsON_QA_PBI
# MAGIC     ,d.IsON_PROD_PBI
# MAGIC FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_displayaudit d
# MAGIC LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
# MAGIC
# MAGIC WHERE
# MAGIC   d.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC
# MAGIC GROUP BY
# MAGIC     d.Country
# MAGIC     ,d.Source
# MAGIC     ,d.ActivityDateKey
# MAGIC     ,TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd')
# MAGIC     ,d.ExecAccountId
# MAGIC     ,xxhash64(d.ExecAccountId)
# MAGIC     ,AccountExternalId14NumHash
# MAGIC     ,d.ExecProductId
# MAGIC     ,xxhash64(d.ExecProductId)
# MAGIC     ,d.SalesRepId
# MAGIC     ,xxhash64(d.SalesRepId)
# MAGIC     ,d.SalesTerritoryId
# MAGIC     ,xxhash64(d.SalesTerritoryId)
# MAGIC     ,fc.CycleId
# MAGIC     ,xxhash64(fc.CycleId)
# MAGIC     ,fc.CallType
# MAGIC     ,fc.CallType_LOV
# MAGIC     ,d.PartitionCode
# MAGIC     ,d.IsON_QA_PBI
# MAGIC     ,d.IsON_PROD_PBI
# MAGIC
# MAGIC UNION ALL
# MAGIC
# MAGIC SELECT
# MAGIC     d.Country
# MAGIC     ,d.Source
# MAGIC     ,d.ActivityDateKey as DateKey
# MAGIC     ,TO_TIMESTAMP(string(d.ActivityDateKey), 'yyyyMMdd') as Date
# MAGIC     ,d.ExecAccountId
# MAGIC     ,xxhash64(d.ExecAccountId) as ExecAccountIdNumHash
# MAGIC     ,AccountExternalId14NumHash
# MAGIC     ,d.ExecProductId
# MAGIC     ,xxhash64(d.ExecProductId) as ExecProductIdNumHash
# MAGIC     ,d.SalesRepId
# MAGIC     ,xxhash64(d.SalesRepId) as SalesRepIdNumHash
# MAGIC     ,d.SalesTerritoryId
# MAGIC     ,xxhash64(d.SalesTerritoryId) as SalesTerritoryIdNumHash
# MAGIC     ,fc.CycleId
# MAGIC     ,xxhash64(fc.CycleId) as CycleIdNumHash
# MAGIC     ,fc.CallType
# MAGIC     ,fc.CallType_LOV
# MAGIC 	,CASE WHEN p.isPrimaryDisplay  = 1  THEN InStock ELSE 0 END AS IsPrimaryDisplay
# MAGIC 	,CASE WHEN p.isSecondaryDisplay = 1 THEN InStock ELSE 0 END AS IsSecondaryDisplay
# MAGIC     ,null as PDBrandBlock
# MAGIC     ,null as PDEyeLevel
# MAGIC     ,null as PDOptionalFieldA
# MAGIC     ,null as PDShelfTray
# MAGIC     ,null as PDWithinCategory
# MAGIC     ,null as SDCTU
# MAGIC     ,null as SDFSDU
# MAGIC     ,null as SDOptionalFieldA
# MAGIC     ,null as SDOptionalFieldB
# MAGIC     ,null as SDShelfHang
# MAGIC     ,d.PartitionCode
# MAGIC     ,d.IsON_QA_PBI
# MAGIC     ,d.IsON_PROD_PBI
# MAGIC FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_distributionaudit d
# MAGIC 	 join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct p
# MAGIC 	 on d.ExecProductId = p.ExecProductId
# MAGIC      left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on d.callid = fc.callid
# MAGIC
# MAGIC where
# MAGIC   (p.isPrimaryDisplay  = 1   or p.isSecondaryDisplay = 1 )
# MAGIC   and d.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC   and d.isDeleted = False
# MAGIC
# MAGIC   ) q
# MAGIC
# MAGIC          --adding here knitting
# MAGIC          LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC          ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC          LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC          ON              q.ExecProductId = erp.productid
# MAGIC          and q.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC          LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC          ON              q.execaccountid = rc.customerid
# MAGIC          and q.source != 'Veeva'
# MAGIC
# MAGIC
# MAGIC          LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC          ON              q.SalesRepId = rs.salesrepid
# MAGIC          and q.source != 'Veeva'
# MAGIC
# MAGIC          LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC          ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC
# MAGIC
# MAGIC
# MAGIC          --end of knitting

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_surveys (
# MAGIC   SurveyId COMMENT 'Foreign Key to Survey Table',
# MAGIC   SurveyIdNumHash,
# MAGIC   SurveySrcId COMMENT 'Local system key',
# MAGIC   SurveyQuestionId COMMENT 'Foreign Key to SurveyQuestion Table',
# MAGIC   SurveyQuestionSrcId COMMENT 'Local system key',
# MAGIC   QuestionResponseId COMMENT 'Unique Key of record',
# MAGIC   QuestionResponseSrcId COMMENT 'Unique Key of record',
# MAGIC   Country COMMENT '2 digit country code',
# MAGIC   Source COMMENT 'Source CRM System',
# MAGIC   IsDeleted COMMENT 'System flag this show if record is soft deleted',
# MAGIC   CreatedDate COMMENT 'Date record was created',
# MAGIC   QuestionResponseDate COMMENT 'Date record was created',
# MAGIC   QuestionResponseDateInt,
# MAGIC   LastModifiedDate COMMENT 'Date that record was last modified',
# MAGIC   ETLDate COMMENT 'Date record was processed in the sales execution pipeline',
# MAGIC   SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesRepSrcId COMMENT 'Salesrep sourcekey',
# MAGIC   ExecProductId COMMENT 'Foreign Key to ExecProduct Table',
# MAGIC   ExecProductIdNumHash,
# MAGIC   ExecProductSrcId COMMENT 'Foreign Key to ExecProduct Table',
# MAGIC   accountID COMMENT 'Unique Key for Account',
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   SalesTerritoryId,
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   SurveyName COMMENT 'Name of Survey',
# MAGIC   StartDate COMMENT 'Start Date for this survey to be valid',
# MAGIC   StartDateInt,
# MAGIC   EndDate COMMENT 'End Date for this survey',
# MAGIC   AssignmentType COMMENT 'Survey assignment type',
# MAGIC   Status COMMENT 'Status based on approval process',
# MAGIC   EnableEmployeeComment COMMENT 'Comment ',
# MAGIC   SurveyQuestion COMMENT 'Name of Question',
# MAGIC   QuestionOrder COMMENT 'Order to ask questions',
# MAGIC   IsCoachingObjectiveQuestion COMMENT 'Related to Coaching',
# MAGIC   QuestionType COMMENT 'Question Type',
# MAGIC   SurveyResponse COMMENT 'Survey Response',
# MAGIC   SurveyResponseDecimal,
# MAGIC   AdditionalComment COMMENT 'Additional Comment about the response',
# MAGIC   MaxScore COMMENT 'Mxximum Response Score',
# MAGIC   -- newspage specific start
# MAGIC   CallId,
# MAGIC   CallIdNumHash,
# MAGIC   CallSrcId,
# MAGIC   CallType,
# MAGIC   CallType_LOV,
# MAGIC   QuestionGroupDesc,
# MAGIC   ParentSurveyQuestion,
# MAGIC   SurveyResponseCode,
# MAGIC   Score,
# MAGIC   -- newspage specific end
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1684409477')
# MAGIC AS
# MAGIC SELECT
# MAGIC q.SurveyId
# MAGIC , q.SurveyIdNumHash
# MAGIC , q.SurveySrcId
# MAGIC , q.SurveyQuestionId
# MAGIC , q.SurveyQuestionSrcId
# MAGIC , q.QuestionResponseId
# MAGIC , q.QuestionResponseSrcId
# MAGIC , q.Country
# MAGIC , q.Source
# MAGIC , q.IsDeleted
# MAGIC , q.CreatedDate
# MAGIC , q.QuestionResponseDate
# MAGIC , q.QuestionResponseDateInt
# MAGIC , q.LastModifiedDate
# MAGIC , q.ETLDate
# MAGIC , COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                             --knitting
# MAGIC , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepIdNumHash)) as SalesRepIdNumHash                     --knitting
# MAGIC , COALESCE(rs.RelatedSalesRepSrcId, q.salesrepsrcid) AS SalesRepSrcId                                    --knitting
# MAGIC , COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId                                       --knitting
# MAGIC , xxhash64(COALESCE(erp.relatedproductid, q.ExecProductIdNumHash)) as ExecProductIdNumHash               --knitting
# MAGIC , COALESCE(erp.RelatedProductSrcId, q.ExecProductSrcId) AS ExecProductSrcId                              --knitting
# MAGIC , COALESCE(rc.relatedcustomerid, q.accountID) AS accountID                                               --knitting
# MAGIC , COALESCE(rc.relatedcustomerid, q.accountID) AS ExecAccountId                                           --knitting
# MAGIC , xxhash64(COALESCE(rc.relatedcustomerid, q.accountID)) as ExecAccountIdNumHash                          --knitting
# MAGIC , CASE
# MAGIC     WHEN q.Source = 'Newspage_PH' THEN q.salesterritoryid
# MAGIC     ELSE COALESCE(ut.salesterritoryid, q.salesterritoryid)
# MAGIC   END AS SalesTerritoryId
# MAGIC
# MAGIC , CASE
# MAGIC   WHEN q.Source = 'Newspage_PH' THEN xxhash64(q.salesterritoryid)
# MAGIC   ELSE xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid))
# MAGIC END AS  SalesTerritoryIdNumHash
# MAGIC , AccountExternalId14NumHash
# MAGIC , q.SurveyName
# MAGIC , q.StartDate
# MAGIC , q.StartDateInt
# MAGIC , q.EndDate
# MAGIC , q.AssignmentType
# MAGIC , q.Status
# MAGIC , q.EnableEmployeeComment
# MAGIC , q.SurveyQuestion
# MAGIC , q.QuestionOrder
# MAGIC , q.IsCoachingObjectiveQuestion
# MAGIC , q.QuestionType
# MAGIC , q.SurveyResponse
# MAGIC , q.SurveyResponseDecimal
# MAGIC , q.AdditionalComment
# MAGIC , q.MaxScore
# MAGIC , q.CallId
# MAGIC , q.CallIdNumHash
# MAGIC , q.CallSrcId
# MAGIC , q.CallType
# MAGIC , q.CallType_LOV
# MAGIC , q.QuestionGroupDesc
# MAGIC , q.ParentSurveyQuestion
# MAGIC , q.SurveyResponseCode
# MAGIC , q.Score
# MAGIC , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC , q.IsON_QA_PBI
# MAGIC , q.IsON_PROD_PBI
# MAGIC   FROM (
# MAGIC
# MAGIC select
# MAGIC   s.SurveyId,
# MAGIC   xxhash64(s.SurveyId) as SurveyIdNumHash,
# MAGIC   s.SurveySrcId,
# MAGIC   sq.SurveyQuestionId,
# MAGIC   sq.SurveyQuestionSrcId,
# MAGIC   qr.QuestionResponseId,
# MAGIC   qr.QuestionResponseSrcId,
# MAGIC   s.Country,
# MAGIC   s.Source,
# MAGIC   s.IsDeleted,
# MAGIC   s.CreatedDate,
# MAGIC   qr.CreatedDate AS QuestionResponseDate,
# MAGIC   cast(left(cast(replace(qr.CreatedDate,'-','') as string), 8) as int) QuestionResponseDateInt,
# MAGIC   s.LastModifiedDate,
# MAGIC   s.ETLDate,
# MAGIC   sr.SalesRepId,
# MAGIC   xxhash64(sr.SalesRepId) as SalesRepIdNumHash,
# MAGIC   sr.SalesRepSrcId,
# MAGIC   s.ExecProductId,
# MAGIC   xxhash64(s.ExecProductId) as ExecProductIdNumHash,
# MAGIC   s.ExecProductSrcId,
# MAGIC   st.accountID,
# MAGIC   ac.ExecAccountId,
# MAGIC   xxhash64(ac.execAccountId) as ExecAccountIdNumHash,
# MAGIC   qr.SalesTerritoryId,
# MAGIC   xxhash64(ac.ExternalId14) as AccountExternalId14NumHash,
# MAGIC   s.SurveyName,--questionID
# MAGIC   s.StartDate, --auditDateKey
# MAGIC   cast(left(cast(replace(s.StartDate,'-','') as string), 8) as int) StartDateInt,
# MAGIC   s.EndDate,
# MAGIC   s.AssignmentType,
# MAGIC   s.Status,
# MAGIC   s.EnableEmployeeComment,
# MAGIC   sq.SurveyQuestion, -- response
# MAGIC   sq.QuestionOrder,
# MAGIC   sq.IsCoachingObjectiveQuestion,
# MAGIC   sq.QuestionType, --visionType: In Call, Disrupt, Discover, Subskill
# MAGIC   qr.SurveyResponse,
# MAGIC   case
# MAGIC   when  Ucase(SurveyResponse) in ('SI', 'YES', 'JA', '??', 'SÃ?')
# MAGIC      OR Ucase(SurveyResponse) like 'SI %'
# MAGIC      OR Ucase(SurveyResponse) like 'YES %'
# MAGIC      OR Ucase(SurveyResponse) like 'JA %'
# MAGIC      OR Ucase(SurveyResponse) like '?? %'
# MAGIC      OR Ucase(SurveyResponse) like 'SÃŒ %'
# MAGIC   then 1
# MAGIC   when  Ucase(SurveyResponse) in ('NO', 'NEIN', '???', 'NÃƒO')
# MAGIC      OR Ucase(SurveyResponse) like 'NO %'
# MAGIC      OR Ucase(SurveyResponse) like 'NEIN %'
# MAGIC      OR Ucase(SurveyResponse) like '??? %'
# MAGIC      OR Ucase(SurveyResponse) like 'NÃƒO %'
# MAGIC   then 0
# MAGIC  end SurveyResponseDecimal,
# MAGIC   qr.AdditionalComment,
# MAGIC   --qr. Score,
# MAGIC   qr.MaxScore,
# MAGIC   -- newspage specific start
# MAGIC   null as CallId,
# MAGIC   null as CallIdNumHash,
# MAGIC   null as CallSrcId,
# MAGIC   null as CallType,
# MAGIC   null as CallType_LOV,
# MAGIC   null as QuestionGroupDesc,
# MAGIC   null as ParentSurveyQuestion,
# MAGIC   null as SurveyResponseCode,
# MAGIC   null as Score,
# MAGIC   -- newspage specific end
# MAGIC   p.PartitionCode,
# MAGIC   s.IsON_QA_PBI,
# MAGIC   s.IsON_PROD_PBI
# MAGIC from
# MAGIC    trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_survey s
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_surveyQuestion sq
# MAGIC    on s.SurveyId = sq.SurveyId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_questionResponse qr
# MAGIC    on sq.SurveyQuestionId = qr.SurveyQuestionId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_surveytarget st
# MAGIC    on qr.SurveyTargetId = st.SurveyTargetId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr
# MAGIC    on st.SalesRepId = sr.SalesRepId
# MAGIC    join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions as p
# MAGIC    on p.PartitionColumn1 = s.Country
# MAGIC    and p.PartitionColumn2 = s.Source
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct pr on pr.execproductid = s.execproductid
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 AS ac
# MAGIC    ON st.accountid = ac.accountid
# MAGIC where
# MAGIC   s.Source like 'Veeva%'
# MAGIC   AND sr.Channel in ('Pharmacy', 'Both')
# MAGIC   --and s.DQ = 1
# MAGIC   and st.Status = 'Submitted_vod' --others: : Development_vod, Saved_vod, Late_Submission_vod, Pending_vod,
# MAGIC   and s.Status in ('Published_vod')
# MAGIC   and sr.IsLatest = 'true'
# MAGIC   AND ac.IsLatest = 'true'
# MAGIC   and s.IsDeleted = False
# MAGIC     UNION ALL
# MAGIC select -- newspage
# MAGIC   s.SurveyId,
# MAGIC   xxhash64(s.SurveyId) as SurveyIdNumHash,
# MAGIC   s.SurveySrcId,
# MAGIC   sq.SurveyQuestionId,
# MAGIC   sq.SurveyQuestionSrcId,
# MAGIC   qr.QuestionResponseId,
# MAGIC   qr.QuestionResponseSrcId,
# MAGIC   s.Country,
# MAGIC   s.Source,
# MAGIC   s.IsDeleted,
# MAGIC   s.CreatedDate,
# MAGIC   qr.CreatedDate AS QuestionResponseDate,
# MAGIC   cast(left(cast(replace(qr.CreatedDate,'-','') as string), 8) as int) QuestionResponseDateInt,
# MAGIC   s.LastModifiedDate,
# MAGIC   s.ETLDate,
# MAGIC   qr.SalesRepId,
# MAGIC   xxhash64(qr.SalesRepId) as SalesRepIdNumHash,
# MAGIC   qr.SalesRepSrcId,
# MAGIC   null as ExecProductId,
# MAGIC   xxhash64(null) as ExecProductIdNumHash,
# MAGIC   null as ExecProductSrcId,
# MAGIC   qr.AccountID,
# MAGIC   qr.AccountID AS ExecAccountId,
# MAGIC   xxhash64(qr.AccountId) as ExecAccountIdNumHash,
# MAGIC   qr.SalesTerritoryId,
# MAGIC   fc.AccountExternalId14NumHash,
# MAGIC   s.SurveyName,
# MAGIC   s.StartDate,
# MAGIC   cast(left(cast(replace(s.StartDate,'-','') as string), 8) as int) StartDateInt,
# MAGIC   s.EndDate,
# MAGIC   s.AssignmentType,
# MAGIC   s.Status,
# MAGIC   s.EnableEmployeeComment,
# MAGIC   sq.SurveyQuestion,
# MAGIC   sq.QuestionOrder,
# MAGIC   sq.IsCoachingObjectiveQuestion,
# MAGIC   sq.QuestionType,
# MAGIC   qr.SurveyResponse,
# MAGIC   null as SurveyResponseDecimal,
# MAGIC   qr.AdditionalComment,
# MAGIC   --qr. Score,
# MAGIC   qr.MaxScore,
# MAGIC   -- newspage specific start
# MAGIC   qr.CallId,
# MAGIC   xxhash64(qr.CallId) as CallIdNumHash,
# MAGIC   qr.CallSrcId,
# MAGIC   fc.CallType,
# MAGIC   fc.CallType_LOV,
# MAGIC   sq.QuestionGroupDesc,
# MAGIC   sqp.SurveyQuestion, -- parent SurveyQuestion
# MAGIC   qr.SurveyResponseCode,
# MAGIC   qr.Score,
# MAGIC   -- newspage specific end
# MAGIC   p.PartitionCode,
# MAGIC   s.IsON_QA_PBI,
# MAGIC   s.IsON_PROD_PBI
# MAGIC from
# MAGIC    trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_survey s
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_surveyQuestion sq on s.SurveyId = sq.SurveyId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_surveyQuestion sqp on sqp.SurveyQuestionId = sq.ParentSurveyQuestionId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_questionResponse qr on sq.SurveyQuestionId = qr.SurveyQuestionId
# MAGIC    left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc on fc.callid = qr.callid
# MAGIC    join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions as p on p.PartitionColumn1 = s.Country and p.PartitionColumn2 = s.Source
# MAGIC where s.Status in ('Published_vod') and s.IsDeleted = False and s.Source = 'Newspage_PH'
# MAGIC )q
# MAGIC
# MAGIC  --adding here knitting
# MAGIC           LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC           ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC           LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC           ON              q.ExecProductId = erp.productid
# MAGIC           and q.source != 'Veeva'
# MAGIC
# MAGIC           LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC           ON              q.execaccountid = rc.customerid
# MAGIC           and q.source != 'Veeva'
# MAGIC
# MAGIC           LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC           ON              q.SalesRepId = rs.salesrepid
# MAGIC           and q.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC          --end of knitting

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_survey_t (
# MAGIC   SurveyId,
# MAGIC   SurveyIdNumHash,
# MAGIC   Question COMMENT 'Response',
# MAGIC   SurveyName COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   ExecAccountId COMMENT 'Key to ExecAccount',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   AccountExternalId14NumHash,
# MAGIC   AccountId,
# MAGIC   AccountIdNumHash,
# MAGIC   SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   SurveyDateKey COMMENT 'Foreign key to Dates Table',
# MAGIC   SurveyDate,
# MAGIC   Response,
# MAGIC   ResponseDecimal COMMENT 'Detailing Duration in Seconds',
# MAGIC   VisionScore COMMENT 'Vision Score',
# MAGIC   SurveyType COMMENT 'Vision Score Type',
# MAGIC   VisionTarget,
# MAGIC   SurveyCategory,
# MAGIC   ScorecardName,
# MAGIC   SurveyTypeClass COMMENT 'Class',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   PeriodLastCall,
# MAGIC   -- newspage specific start
# MAGIC   CallId,
# MAGIC   CallIdNumHash,
# MAGIC   CallType COMMENT 'Global list of call types such as Individual',
# MAGIC   CallType_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   QuestionGroupDesc,
# MAGIC   ParentSurveyQuestion,
# MAGIC   SurveyResponseCode,
# MAGIC   SurveyResponse,
# MAGIC   Score,
# MAGIC   Brand,
# MAGIC   Brand_LOV,
# MAGIC   Measurement,
# MAGIC   AchievedPercentage,
# MAGIC   VisionKey,
# MAGIC   ScorecardSrcId,
# MAGIC   LineCD,
# MAGIC   -- newspage specific end
# MAGIC   Country COMMENT 'Country Code Used to Partition Data',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661509270')
# MAGIC AS
# MAGIC SELECT
# MAGIC q.SurveyId
# MAGIC , q.SurveyIdNumHash
# MAGIC , q.response
# MAGIC , q.QuestionId
# MAGIC , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId                                           --knitting
# MAGIC , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash               --knitting
# MAGIC , AccountExternalId14NumHash
# MAGIC , COALESCE(rc.relatedcustomerid, q.accountID) AS AccountId                                               --knitting
# MAGIC , xxhash64(COALESCE(rc.relatedcustomerid, q.accountID)) as AccountIdNumHash               --knitting
# MAGIC , COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                             --knitting
# MAGIC , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                     --knitting
# MAGIC ,CASE
# MAGIC   WHEN q.Source = 'Newspage_PH' THEN q.salesterritoryid
# MAGIC   ELSE COALESCE(ut.salesterritoryid, q.salesterritoryid)
# MAGIC END AS salesterritoryid                                         --knitting change
# MAGIC ,CASE
# MAGIC   WHEN q.Source = 'Newspage_PH' THEN xxhash64(q.salesterritoryid)
# MAGIC   ELSE xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid))
# MAGIC END AS SalesTerritoryIdNumHash
# MAGIC -- , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC -- , xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC ,q.auditdatekey
# MAGIC
# MAGIC ,q.auditdate
# MAGIC ,q.response AS Response
# MAGIC ,q.VisionRepCheck
# MAGIC ,q.VisionScore
# MAGIC ,q.visiontype
# MAGIC ,q.VisionTarget
# MAGIC ,q.SurveyCategory
# MAGIC ,q.ScorecardName
# MAGIC ,q.QuestionClass
# MAGIC ,q.CycleId
# MAGIC ,q.CycleIdNumHash
# MAGIC ,q.PeriodLastCall
# MAGIC ,q.CallId
# MAGIC ,q.CallIdNumHash
# MAGIC ,q.CallType
# MAGIC ,q.CallType_LOV
# MAGIC ,q.QuestionGroupDesc
# MAGIC ,q.ParentSurveyQuestion
# MAGIC ,q.SurveyResponseCode
# MAGIC ,q.SurveyResponse
# MAGIC ,q.Score
# MAGIC ,q.Brand
# MAGIC ,q.Brand_LOV
# MAGIC ,q.Measurement
# MAGIC ,q.AchievedPercentage
# MAGIC ,q.VisionKey
# MAGIC ,q.ScorecardSrcId
# MAGIC ,q.LineCD
# MAGIC ,q.Country
# MAGIC ,q.Source
# MAGIC , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC ,q.IsON_QA_PBI
# MAGIC ,q.IsON_PROD_PBI
# MAGIC FROM
# MAGIC (
# MAGIC
# MAGIC select
# MAGIC   v.AuditId as SurveyId
# MAGIC   , xxhash64(v.AuditId) as SurveyIdNumHash
# MAGIC   , v.response
# MAGIC   , v.QuestionId
# MAGIC   , v.ExecAccountId
# MAGIC   , xxhash64(v.execaccountid) as ExecAccountIdNumHash
# MAGIC   , c.AccountExternalId14NumHash
# MAGIC   , a.accountId
# MAGIC   , xxhash64(a.accountId) as AccountIdNumHash
# MAGIC   , v.SalesRepId
# MAGIC   , xxhash64(v.salesrepid) as SalesRepIdNumHash
# MAGIC   , v.SalesTerritoryId
# MAGIC   , xxhash64(v.salesterritoryid) as SalesTerritoryIdNumHash
# MAGIC   , v.auditdatekey
# MAGIC   , TO_TIMESTAMP(string(v.auditdatekey), 'yyyyMMdd') AS auditdate
# MAGIC   , null
# MAGIC   , v.VisionRepCheck
# MAGIC   , CASE
# MAGIC       WHEN v.source = 'Newspage_PH' THEN v.AchievedScore
# MAGIC       ELSE v.VisionScore
# MAGIC     END AS VisionScore
# MAGIC   , v.visiontype
# MAGIC   , CASE
# MAGIC       WHEN v.source = 'Newspage_PH' THEN TargetScore
# MAGIC       WHEN VisionWeight IS NULL THEN 0
# MAGIC       ELSE cast(v.VisionWeight AS int)
# MAGIC     END AS VisionTarget
# MAGIC   , v.VisionCategory AS SurveyCategory
# MAGIC   , v.ScorecardName
# MAGIC   , v.QuestionClass --QuestionClass
# MAGIC   , c.cycleid
# MAGIC   , xxhash64(c.cycleid) as CycleIdNumHash
# MAGIC    , CASE WHEN c.calldatekey = MAX(c.calldatekey) OVER(PARTITION BY c.cycleid, c.execaccountid,c.salesrepid) THEN 'Y' ELSE 'N' END AS PeriodLastCall
# MAGIC   -- newspage specific start
# MAGIC   , null as CallId
# MAGIC   , null as CallIdNumHash
# MAGIC   , null as CallType
# MAGIC   , null as CallType_LOV
# MAGIC   , null as QuestionGroupDesc
# MAGIC   , null as ParentSurveyQuestion
# MAGIC   , null as SurveyResponseCode
# MAGIC   , null as SurveyResponse
# MAGIC   , null as Score
# MAGIC   , v.Brand
# MAGIC   , v.Brand_LOV
# MAGIC   , v.Measurement
# MAGIC   , v.AchievedPercentage/100.0 as AchievedPercentage
# MAGIC   , v.VisionKey
# MAGIC   , v.ScorecardSrcId
# MAGIC   , RIGHT(v.AuditSrcId, length(v.AuditSrcId) - CHARINDEX('_', v.AuditSrcId)) as LineCD
# MAGIC   -- newspage specific end
# MAGIC   , v.country
# MAGIC   , v.source
# MAGIC   , v.PartitionCode
# MAGIC   , v.IsON_QA_PBI
# MAGIC   , v.IsON_PROD_PBI
# MAGIC from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_visionstoreaudit v
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t c on c.callid = v.callid
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 as a on a.execaccountid = v.ExecAccountId
# MAGIC where
# MAGIC   v.auditdatekey >= year(current_date())-5||'0101'
# MAGIC   and a.IsLatest = 'true'
# MAGIC   and v.isDeleted = False
# MAGIC union
# MAGIC select
# MAGIC   SurveyId
# MAGIC   , SurveyIdNumHash
# MAGIC   , SurveyQuestion
# MAGIC   , SurveyName
# MAGIC   , ExecAccountId
# MAGIC   , xxhash64(execAccountId) as ExecAccountIdNumHash
# MAGIC   , AccountExternalId14NumHash
# MAGIC   , AccountId
# MAGIC   , xxhash64(accountId) as AccountIdNumHash
# MAGIC   , SalesRepId
# MAGIC   , xxhash64(SalesRepId) as SalesRepIdNumHash
# MAGIC   , SalesTerritoryId
# MAGIC   , xxhash64(salesterritoryid) as SalesTerritoryIdNumHash
# MAGIC   , QuestionResponseDateInt
# MAGIC   , TO_TIMESTAMP(string(QuestionResponseDateInt), 'yyyyMMdd') AS QuestionResponseDate
# MAGIC   , SurveyResponse
# MAGIC   , SurveyResponseDecimal
# MAGIC   , null
# MAGIC   , QuestionType
# MAGIC   , 0
# MAGIC   , null
# MAGIC   , null
# MAGIC   , null --QuestionClass
# MAGIC   , null
# MAGIC   , null
# MAGIC   , null
# MAGIC   -- newspage specific start
# MAGIC   , CallId
# MAGIC   , CallIdNumHash
# MAGIC   , CallType
# MAGIC   , CallType_LOV
# MAGIC   , QuestionGroupDesc
# MAGIC   , ParentSurveyQuestion
# MAGIC   , SurveyResponseCode
# MAGIC   , SurveyResponse
# MAGIC   , Score
# MAGIC   , null as Brand
# MAGIC   , null as Brand_LOV
# MAGIC   , null as Measurement
# MAGIC   , null as AchievedPercentage
# MAGIC   , null as VisionKey
# MAGIC   , null as ScorecardSrcId
# MAGIC   , null as LineCD
# MAGIC
# MAGIC   -- newspage specific end
# MAGIC   , Country
# MAGIC   , Source
# MAGIC   , PartitionCode
# MAGIC   ,IsON_QA_PBI
# MAGIC   ,IsON_PROD_PBI
# MAGIC   from
# MAGIC   trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_surveys
# MAGIC   where
# MAGIC     QuestionResponseDateInt >= year(current_date())-5||'0101'
# MAGIC   )q
# MAGIC
# MAGIC      --adding here knitting
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              q.execaccountid = rc.customerid
# MAGIC     and q.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              q.SalesRepId = rs.salesrepid
# MAGIC     and q.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC   ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1
# MAGIC     --end of knitting

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_posmaudit_t (
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   ExecAccountId COMMENT 'Key to ExecAccount',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
# MAGIC   ExecProductIdNumHash,
# MAGIC   SalesRepId COMMENT 'Foreign key to SalesRep or SalesRepHistory (SCD) table',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesTerritoryId COMMENT 'Foreign key to SalesTerritory or SalesTerritoryHistory (SCD) table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   ActivityDateKey COMMENT 'Foreign Key to Dates Table',
# MAGIC   ActivityDate,
# MAGIC   Country COMMENT 'Source of Data',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   isAudited COMMENT 'Was the SKU Audited',
# MAGIC   isCompliant COMMENT 'Is Compliant to Audit Criteria',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425246')
# MAGIC AS
# MAGIC select q.CycleId
# MAGIC        , q.CycleIdNumHash
# MAGIC        , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId                                           --knitting
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash               --knitting
# MAGIC        , COALESCE(erp.relatedproductid, q.ExecProductId) AS ExecProductId                                       --knitting
# MAGIC        , xxhash64(COALESCE(erp.relatedproductid, q.ExecProductId)) as ExecProductIdNumHash               --knitting
# MAGIC        , COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                             --knitting
# MAGIC        , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                     --knitting
# MAGIC        , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC        , xxhash64(COALESCE(ut.salesterritoryid, q.salesterritoryid)) as SalesTerritoryIdNumHash                             --knitting change
# MAGIC        , q.ActivityDateKey
# MAGIC        , q.ActivityDate
# MAGIC        , q.Country
# MAGIC        , q.Source
# MAGIC        , q.isAudited
# MAGIC        , q.isCompliant
# MAGIC        ,COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC        , q.IsON_QA_PBI
# MAGIC        , q.IsON_PROD_PBI
# MAGIC   from (
# MAGIC select
# MAGIC   pa.CycleId
# MAGIC   ,xxhash64(pa.CycleId) as CycleIdNumHash
# MAGIC   ,pa.ExecAccountId
# MAGIC   ,xxhash64(pa.ExecAccountId) as ExecAccountIdNumHash
# MAGIC   ,pa.ExecProductId
# MAGIC   ,xxhash64(pa.ExecProductId) as ExecProductIdNumHash
# MAGIC   ,pa.SalesRepId
# MAGIC   ,xxhash64(pa.SalesRepId) as SalesRepIdNumHash
# MAGIC   ,pa.SalesTerritoryId
# MAGIC   ,xxhash64(pa.SalesTerritoryId) as SalesTerritoryIdNumHash
# MAGIC   ,pa.ActivityDateKey
# MAGIC   ,TO_TIMESTAMP(string(pa.ActivityDateKey), 'yyyyMMdd') AS ActivityDate
# MAGIC   ,pa.Country
# MAGIC   ,pa.Source
# MAGIC   ,pa.isAudited
# MAGIC   ,pa.isCompliant
# MAGIC   ,pa.PartitionCode
# MAGIC   ,pa.IsON_QA_PBI
# MAGIC   ,pa.IsON_PROD_PBI
# MAGIC from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_posmaudit pa
# MAGIC
# MAGIC where
# MAGIC    pa.ActivityDateKey >= year(current_date())-5||'0101'
# MAGIC   and pa.isDeleted = False
# MAGIC
# MAGIC     ) q
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              q.execaccountid = rc.customerid
# MAGIC     and q.source != 'Veeva' --not needed, as this view has only universal data
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_execrelatedproduct erp
# MAGIC     ON              q.ExecProductId = erp.productid
# MAGIC     and q.source != 'Veeva'
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              q.SalesRepId = rs.salesrepid
# MAGIC     and q.source != 'Veeva'  --not needed, as this view has only universal data
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_routeexecution_t (
# MAGIC   RoutePlanId COMMENT 'Integer RoutePlanId',
# MAGIC   RoutePlanIdNumHash,
# MAGIC   RouteId COMMENT 'Integer RouteId',
# MAGIC   RouteIdNumHash,
# MAGIC   VisitDateKey COMMENT 'DateTime of Planned Visit in the INT format',
# MAGIC   VisitDate,
# MAGIC   SalesRepId COMMENT 'Foreign Key to SalesRep',
# MAGIC   SalesRepIdNumHash,
# MAGIC   ExecAccountId COMMENT 'Foreign Key to SalesRep',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   Country,
# MAGIC   callid COMMENT 'Primary Key for the Call, which is a composite key consisting of a code for the source + CallSrcId',
# MAGIC   callidNumHash,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661509570')
# MAGIC AS
# MAGIC SELECT q.RoutePlanId
# MAGIC        , q.RoutePlanIdNumHash
# MAGIC        , q.RouteId
# MAGIC        , q.RouteIdNumHash
# MAGIC        , q.VisitDateKey
# MAGIC        , q.VisitDate
# MAGIC        , COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                              --knitting change
# MAGIC        , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                           --knitting change
# MAGIC        , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS ExecAccountId                                             --knitting change
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash                             --knitting change
# MAGIC        , q.Source
# MAGIC        , q.Country
# MAGIC        , q.callid
# MAGIC        , q.callidNumHash
# MAGIC        , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC        , q.IsON_QA_PBI
# MAGIC        , q.IsON_PROD_PBI
# MAGIC   FROM (
# MAGIC SELECT
# MAGIC   rp.RoutePlanId,
# MAGIC   xxhash64(rp.RoutePlanId) as RoutePlanIdNumHash,
# MAGIC   rp.RouteId,
# MAGIC   xxhash64(rp.RouteId) as RouteIdNumHash,
# MAGIC   rp.VisitDateKey,
# MAGIC   TO_TIMESTAMP(string(rp.VisitDateKey), 'yyyyMMdd') AS VisitDate,
# MAGIC   rp.SalesRepId,
# MAGIC   xxhash64(rp.SalesRepId) as SalesRepIdNumHash,
# MAGIC   rp.ExecAccountId,
# MAGIC   xxhash64(rp.ExecAccountId) as ExecAccountIdNumHash,
# MAGIC   rp.Source,
# MAGIC   rp.Country,
# MAGIC   c.callid,
# MAGIC   xxhash64(c.callid) as callidNumHash,
# MAGIC   rp.PartitionCode,
# MAGIC   rp.IsON_QA_PBI,
# MAGIC   rp.IsON_PROD_PBI
# MAGIC FROM
# MAGIC   trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_routeplan rp
# MAGIC   LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t c
# MAGIC   ON c.ExecAccountId = rp.ExecAccountId
# MAGIC   AND c.CallDateKey = rp.VisitDateKey
# MAGIC   AND c.SalesRepId = rp.SalesRepId
# MAGIC   AND c.callstatus = 'Completed'
# MAGIC
# MAGIC WHERE
# MAGIC   rp.VisitDateKey >= year(current_date())-5||'0101'
# MAGIC   and rp.isDeleted = False
# MAGIC GROUP BY
# MAGIC   rp.RoutePlanId,
# MAGIC   xxhash64(rp.RoutePlanId),
# MAGIC   rp.RouteId,
# MAGIC   xxhash64(rp.RouteId),
# MAGIC   rp.VisitDateKey,
# MAGIC   TO_TIMESTAMP(string(rp.VisitDateKey), 'yyyyMMdd'),
# MAGIC   rp.SalesRepId,
# MAGIC   xxhash64(rp.SalesRepId),
# MAGIC   rp.ExecAccountId,
# MAGIC   xxhash64(rp.ExecAccountId),
# MAGIC   rp.Source,
# MAGIC   rp.Country,
# MAGIC   c.callid,
# MAGIC   xxhash64(c.callid),
# MAGIC   rp.PartitionCode,
# MAGIC   rp.IsON_QA_PBI,
# MAGIC   rp.IsON_PROD_PBI
# MAGIC  ) q
# MAGIC
# MAGIC  LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC  ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC  LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC  ON              q.execaccountid = rc.customerid
# MAGIC
# MAGIC  LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC  ON              q.SalesRepId = rs.salesrepid
