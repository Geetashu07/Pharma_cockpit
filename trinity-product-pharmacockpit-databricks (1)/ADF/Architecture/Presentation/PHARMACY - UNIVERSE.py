# Databricks notebook source
# MAGIC %md
# MAGIC # Notebook to be deleted?

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_VEEVA (
# MAGIC   salesrepid COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   displayname COMMENT 'Name for display in reports etc',
# MAGIC   SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   classification,
# MAGIC   sapplanto,
# MAGIC   ExternalId14,
# MAGIC   Status,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   datekey,
# MAGIC   Date,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661508172')
# MAGIC AS with dates AS
# MAGIC             (
# MAGIC                  select distinct replace(left(startdate,10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                     where replace(left(startdate,10),'-','') not like '%01'
# MAGIC                  union all
# MAGIC                  (select replace(left(date_add(Date,-1),10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_dates d
# MAGIC                     cross join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions
# MAGIC                     where datekey like '%01')
# MAGIC             ),
# MAGIC       srep_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                    salesrepid
# MAGIC                    ,SalesRepSrcId
# MAGIC                    ,displayname
# MAGIC                    --,salesreprole
# MAGIC                    ,salesrepprofile
# MAGIC                    ,country
# MAGIC                    ,source
# MAGIC                    ,partitioncode
# MAGIC                    ,coalesce(startdate,0) as startdate
# MAGIC                    ,coalesce(enddate, 99999999) as enddate
# MAGIC                    ,IsON_QA_PBI
# MAGIC                    ,IsON_PROD_PBI
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2
# MAGIC             ),
# MAGIC       account_terr AS
# MAGIC             (
# MAGIC                 SELECT execaccountid
# MAGIC                   ,coalesce(startdate,0) as startdate
# MAGIC                   ,coalesce(enddate, 99999999) as enddate
# MAGIC                   ,salesterritoryid
# MAGIC                   ,partitioncode
# MAGIC                 FROM   trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_accountterritory_2
# MAGIC             ),
# MAGIC       account_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                   AccountId
# MAGIC                   , execaccountid
# MAGIC                   , sapplanto
# MAGIC                   , ExternalId14
# MAGIC                   , classification
# MAGIC                   , country
# MAGIC                   , source
# MAGIC                   , partitioncode
# MAGIC                   , Status as Status
# MAGIC                   , coalesce(startdate,0) as startdate
# MAGIC                   , coalesce(enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2
# MAGIC             ),
# MAGIC       uter_date(
# MAGIC                 select
# MAGIC                   a.SalesRepSrcId
# MAGIC                   , a.SalesTerritoryId
# MAGIC                   , a.country
# MAGIC                   , a.source
# MAGIC                   , a.partitioncode
# MAGIC                   , coalesce(a.startdate,0) as startdate
# MAGIC                   , coalesce(a.enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
# MAGIC             ),
# MAGIC        cycle_date AS
# MAGIC             (
# MAGIC                  select
# MAGIC                    cycleid,
# MAGIC                    replace(left(startdate,10),'-','') as startdate,
# MAGIC                    replace(left(enddate,10),'-','') as enddate,
# MAGIC                    partitioncode
# MAGIC                  from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                  WHERE Channel = 'Pharmacy'
# MAGIC             )
# MAGIC select
# MAGIC   srep_date.salesrepid,
# MAGIC   xxhash64(srep_date.salesrepid) as SalesRepIdNumHash,
# MAGIC   srep_date.displayname,
# MAGIC   uter_date.SalesTerritoryId,
# MAGIC   xxhash64(uter_date.salesterritoryid) as SalesTerritoryIdNumHash,
# MAGIC   account_date.accountid,
# MAGIC   xxhash64(account_date.accountid) as accountidNumHash,
# MAGIC   account_date.ExecAccountId,
# MAGIC   xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
# MAGIC   account_date.classification, -- to be removed
# MAGIC   account_date.sapplanto,
# MAGIC   account_date.ExternalId14,
# MAGIC   account_date.Status,
# MAGIC   srep_date.country,
# MAGIC   srep_date.partitioncode,
# MAGIC   cycle_date.CycleId,
# MAGIC   xxhash64(cycle_date.cycleid) as CycleIdNumHash,
# MAGIC   dates.datekey,
# MAGIC   TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') as Date,
# MAGIC   srep_date.IsON_QA_PBI,
# MAGIC   srep_date.IsON_PROD_PBI
# MAGIC from  dates
# MAGIC left join srep_date
# MAGIC   on dates.datekey between srep_date.startdate and srep_date.enddate
# MAGIC   and dates.partitioncode = srep_date.partitioncode
# MAGIC left join uter_date
# MAGIC   on uter_date.salesrepsrcid = srep_date.salesrepsrcid
# MAGIC   and dates.partitioncode = uter_date.partitioncode
# MAGIC   and dates.datekey between uter_date.startdate and uter_date.enddate
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st
# MAGIC   on uter_date.SalesTerritoryId = st.SalesTerritoryId
# MAGIC left join account_terr
# MAGIC   on  st.SalesTerritoryId = account_terr.SalesTerritoryId
# MAGIC   and dates.datekey between account_terr.startdate and account_terr.enddate
# MAGIC   and dates.partitioncode = account_terr.partitioncode
# MAGIC left join account_date
# MAGIC   on  dates.datekey between account_date.startdate and account_date.enddate
# MAGIC   and dates.partitioncode = account_date.partitioncode
# MAGIC   and account_terr.execaccountid = account_date.execaccountid
# MAGIC left join cycle_date
# MAGIC   on dates.datekey between cycle_date.startdate and cycle_date.enddate
# MAGIC   and dates.partitioncode = cycle_date.partitioncode
# MAGIC
# MAGIC WHERE  ((st.country = 'ES' and st.Description like '%ES-HC-FARMACIA %') or st.country != 'ES') -- spain specific condition
# MAGIC   and srep_date.source = 'Veeva'
# MAGIC   and dates.datekey >= year(current_date())-5||'0101'

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_UNIVERSAL (
# MAGIC   SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   displayname COMMENT 'Name for display in reports etc',
# MAGIC   salesterritoryid COMMENT 'Foreign Key to SalesTerritory',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   classification,
# MAGIC   sapplanto,
# MAGIC   ExternalId14,
# MAGIC   Status,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   datekey,
# MAGIC   Date,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661508234')
# MAGIC AS with dates AS
# MAGIC             (
# MAGIC                  select distinct replace(left(startdate,10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                     where replace(left(startdate,10),'-','') not like '%01'
# MAGIC                  union all
# MAGIC                  (select replace(left(date_add(Date,-1),10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_dates d
# MAGIC                     cross join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions
# MAGIC                     where datekey like '%01')
# MAGIC             ),
# MAGIC       srep_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                    salesrepid
# MAGIC                    ,SalesRepSrcId
# MAGIC                    ,displayname
# MAGIC                    ,salesrepprofile
# MAGIC                    ,country
# MAGIC                    ,source
# MAGIC                    ,partitioncode
# MAGIC                    ,coalesce(startdate,0) as startdate
# MAGIC                    ,coalesce(enddate, 99999999) as enddate
# MAGIC                    ,IsON_QA_PBI
# MAGIC                    ,IsON_PROD_PBI
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2
# MAGIC             ),
# MAGIC       account_terr AS
# MAGIC             (
# MAGIC                 SELECT execaccountid
# MAGIC                   ,coalesce(startdate,0) as startdate
# MAGIC                   ,coalesce(enddate, 99999999) as enddate
# MAGIC                   ,salesterritoryid
# MAGIC                   ,partitioncode
# MAGIC                   ,CONCAT(Country, '_', SalesTerritorySrcId) as territoryname
# MAGIC                 FROM  trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_accountterritory_2
# MAGIC             ),
# MAGIC       account_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                   AccountId
# MAGIC                   , execaccountid
# MAGIC                   , sapplanto
# MAGIC                   , ExternalId14
# MAGIC                   , classification
# MAGIC                   , country
# MAGIC                   , source
# MAGIC                   , partitioncode
# MAGIC                   , Status as Status
# MAGIC                   , coalesce(startdate,0) as startdate
# MAGIC                   , coalesce(enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2
# MAGIC
# MAGIC             ),
# MAGIC       uter_date(
# MAGIC                 select
# MAGIC                   a.SalesRepSrcId
# MAGIC                   , a.SalesTerritoryId
# MAGIC                   , a.country
# MAGIC                   , a.source
# MAGIC                   , a.partitioncode
# MAGIC                   , coalesce(a.startdate,0) as startdate
# MAGIC                   , coalesce(a.enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
# MAGIC                 left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b
# MAGIC                 on a.SalesTerritoryId = b.SalesTerritoryId and b.isLatest = 'true'
# MAGIC             ),
# MAGIC        cycle_date AS
# MAGIC             (
# MAGIC                  select
# MAGIC                    cycleid,
# MAGIC                    replace(left(startdate,10),'-','') as startdate,
# MAGIC                    replace(left(enddate,10),'-','') as enddate,
# MAGIC                    partitioncode
# MAGIC                  from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                  WHERE Channel = 'Pharmacy'
# MAGIC             )
# MAGIC SELECT
# MAGIC        COALESCE(rs.RelatedSalesRepId, q.salesrepid) AS SalesRepId                                              --knitting change
# MAGIC        , xxhash64(COALESCE(rs.RelatedSalesRepId, q.salesrepid)) as SalesRepIdNumHash                           --knitting change
# MAGIC        , q.displayname
# MAGIC
# MAGIC 	     , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC        , xxhash64(COALESCE(ut.salesterritoryid, q.SalesTerritoryId)) as SalesTerritoryIdNumHash                     --knitting change
# MAGIC
# MAGIC
# MAGIC        , COALESCE(rc.relatedcustomerid, q.accountid) AS accountid                                             --knitting change
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash                             --knitting change
# MAGIC        , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid                                     --knitting change --disclaimer veeva!
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash                     --knitting change --disclaimer veeva!
# MAGIC
# MAGIC        , q.classification
# MAGIC        , q.sapplanto
# MAGIC        , q.ExternalId14
# MAGIC        , q.Status
# MAGIC        , q.country
# MAGIC        , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC        , q.CycleId
# MAGIC        , q.CycleIdNumHash
# MAGIC        , q.datekey
# MAGIC        , q.Date
# MAGIC        , q.IsON_QA_PBI
# MAGIC        , q.IsON_PROD_PBI
# MAGIC   FROM (
# MAGIC
# MAGIC select
# MAGIC   srep_date.SalesRepId,
# MAGIC   xxhash64(srep_date.salesrepid) as SalesRepIdNumHash,
# MAGIC   srep_date.displayname,
# MAGIC   uter_date.salesterritoryid,
# MAGIC   xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
# MAGIC   account_date.accountid,
# MAGIC   xxhash64(account_date.accountid) as accountidNumHash,
# MAGIC   account_date.ExecAccountId,
# MAGIC   xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
# MAGIC   account_date.classification, -- to be removed
# MAGIC   account_date.sapplanto,
# MAGIC   account_date.ExternalId14,
# MAGIC   account_date.Status,
# MAGIC   srep_date.country,
# MAGIC   srep_date.partitioncode,
# MAGIC   cycle_date.CycleId,
# MAGIC   xxhash64(cycle_date.CycleId) as CycleIdNumHash,
# MAGIC   dates.datekey,
# MAGIC   TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') AS Date,
# MAGIC   srep_date.IsON_QA_PBI,
# MAGIC   srep_date.IsON_PROD_PBI
# MAGIC from  dates
# MAGIC left join srep_date
# MAGIC   on dates.datekey between srep_date.startdate and srep_date.enddate
# MAGIC   and dates.partitioncode = srep_date.partitioncode
# MAGIC left join uter_date
# MAGIC   on uter_date.salesrepsrcid = srep_date.salesrepsrcid
# MAGIC   and dates.partitioncode = uter_date.partitioncode
# MAGIC   and dates.datekey between uter_date.startdate and uter_date.enddate
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st
# MAGIC   on uter_date.SalesTerritoryId = st.SalesTerritoryId
# MAGIC left join account_terr
# MAGIC   on  st.SalesTerritoryId = account_terr.SalesTerritoryId
# MAGIC   and dates.datekey between account_terr.startdate and account_terr.enddate
# MAGIC   and dates.partitioncode = account_terr.partitioncode
# MAGIC left join account_date
# MAGIC   on  dates.datekey between account_date.startdate and account_date.enddate
# MAGIC   and dates.partitioncode = account_date.partitioncode
# MAGIC   and account_terr.execaccountid = account_date.execaccountid
# MAGIC left join cycle_date
# MAGIC   on dates.datekey between cycle_date.startdate and cycle_date.enddate
# MAGIC   and dates.partitioncode = cycle_date.partitioncode
# MAGIC
# MAGIC where srep_date.source = 'Universal'
# MAGIC and dates.datekey >= year(current_date())-5||'0101'
# MAGIC     ) q
# MAGIC
# MAGIC      LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC      ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC      LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC      ON              q.execaccountid = rc.customerid
# MAGIC      --and q.source != 'Veeva' --not needed, as this view has only universal data
# MAGIC
# MAGIC      LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC      ON              q.SalesRepId = rs.salesrepid
# MAGIC      --and q.source != 'Veeva'  --not needed, as this view has only universal data
# MAGIC
# MAGIC 	   LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC      ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_CEGEDIM (
# MAGIC   SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   displayname COMMENT 'Name for display in reports etc',
# MAGIC   SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   classification,
# MAGIC   sapplanto,
# MAGIC   ExternalId14,
# MAGIC   Status,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   datekey,
# MAGIC   Date,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661508313')
# MAGIC AS with dates AS
# MAGIC             (
# MAGIC                  select distinct replace(left(startdate,10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                     where replace(left(startdate,10),'-','') not like '%01'
# MAGIC                  union all
# MAGIC                  (select replace(left(date_add(Date,-1),10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_dates d
# MAGIC                     cross join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions
# MAGIC                     where datekey like '%01')
# MAGIC             ),
# MAGIC       srep_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                    salesrepid
# MAGIC                    ,SalesRepSrcId
# MAGIC                    ,displayname
# MAGIC                    ,salesrepprofile
# MAGIC                    ,country
# MAGIC                    ,source
# MAGIC                    ,partitioncode
# MAGIC                    ,coalesce(startdate,0) as startdate
# MAGIC                    ,coalesce(enddate, 99999999) as enddate
# MAGIC                    ,IsON_QA_PBI
# MAGIC                    ,IsON_PROD_PBI
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2
# MAGIC             ),
# MAGIC       account_terr AS
# MAGIC             (
# MAGIC                 SELECT execaccountid
# MAGIC                   ,coalesce(startdate,0) as startdate
# MAGIC                   ,coalesce(enddate, 99999999) as enddate
# MAGIC                   ,salesterritoryid
# MAGIC                   ,partitioncode
# MAGIC                   ,CONCAT(Country, '_', SalesTerritorySrcId) as territoryname
# MAGIC                 FROM   trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_accountterritory_2
# MAGIC             ),
# MAGIC       account_date as
# MAGIC             (
# MAGIC                 select
# MAGIC                   AccountId
# MAGIC                   , execaccountid
# MAGIC                   , sapplanto
# MAGIC                   , ExternalId14
# MAGIC                   , classification
# MAGIC                   , country
# MAGIC                   , source
# MAGIC                   , partitioncode
# MAGIC                   , Status as Status
# MAGIC                   , coalesce(startdate,0) as startdate
# MAGIC                   , coalesce(enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2
# MAGIC             ),
# MAGIC       uter_date(
# MAGIC                 select
# MAGIC                   a.SalesRepSrcId
# MAGIC                   , a.SalesTerritoryId
# MAGIC                   , a.country
# MAGIC                   , a.source
# MAGIC                   , a.partitioncode
# MAGIC                   , coalesce(a.startdate,0) as startdate
# MAGIC                   , coalesce(a.enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
# MAGIC                 left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b
# MAGIC                 on a.SalesTerritoryId = b.SalesTerritoryId and b.isLatest = 'true'
# MAGIC             ),
# MAGIC        cycle_date AS
# MAGIC             (
# MAGIC                  select
# MAGIC                    cycleid,
# MAGIC                    replace(left(startdate,10),'-','') as startdate,
# MAGIC                    replace(left(enddate,10),'-','') as enddate,
# MAGIC                    partitioncode
# MAGIC                  from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                 WHERE Channel = 'Pharmacy'
# MAGIC             )
# MAGIC
# MAGIC SELECT
# MAGIC        COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                              --knitting change
# MAGIC        , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                           --knitting change
# MAGIC        , q.displayname
# MAGIC 	     , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC        , xxhash64(COALESCE(ut.salesterritoryid, q.SalesTerritoryId)) as SalesTerritoryIdNumHash                     --knitting change
# MAGIC
# MAGIC        , COALESCE(rc.relatedcustomerid, q.accountid) AS accountid                                             --knitting change
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash                             --knitting change
# MAGIC        , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid                                     --knitting change --disclaimer veeva!
# MAGIC        , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash                     --knitting change --disclaimer veeva!
# MAGIC
# MAGIC
# MAGIC        , q.classification
# MAGIC        , q.sapplanto
# MAGIC        , q.ExternalId14
# MAGIC        , q.Status
# MAGIC        , q.country
# MAGIC        , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC        , q.CycleId
# MAGIC        , q.CycleIdNumHash
# MAGIC        , q.datekey
# MAGIC        , q.Date
# MAGIC        , q.IsON_QA_PBI
# MAGIC        , q.IsON_PROD_PBI
# MAGIC   FROM (
# MAGIC select
# MAGIC   srep_date.SalesRepId,
# MAGIC   xxhash64(srep_date.SalesRepId) as SalesRepIdNumHash,
# MAGIC   srep_date.displayname,
# MAGIC   uter_date.SalesTerritoryId,
# MAGIC   xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
# MAGIC   account_date.accountid,
# MAGIC   xxhash64(account_date.accountid) as accountidNumHash,
# MAGIC   account_date.ExecAccountId,
# MAGIC   xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
# MAGIC   account_date.classification, -- to be removed
# MAGIC   account_date.sapplanto,
# MAGIC   account_date.ExternalId14,
# MAGIC   account_date.Status,
# MAGIC   srep_date.country,
# MAGIC   srep_date.partitioncode,
# MAGIC   cycle_date.CycleId,
# MAGIC   xxhash64(cycle_date.CycleId) as CycleIdNumHash,
# MAGIC   dates.datekey,
# MAGIC   TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') as Date,
# MAGIC   srep_date.IsON_QA_PBI,
# MAGIC   srep_date.IsON_PROD_PBI
# MAGIC from  dates
# MAGIC left join srep_date
# MAGIC   on dates.datekey between srep_date.startdate and srep_date.enddate
# MAGIC   and dates.partitioncode = srep_date.partitioncode
# MAGIC left join uter_date
# MAGIC   on uter_date.salesrepsrcid = srep_date.salesrepsrcid
# MAGIC   and dates.partitioncode = uter_date.partitioncode
# MAGIC   and dates.datekey between uter_date.startdate and uter_date.enddate
# MAGIC left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 as st
# MAGIC   on uter_date.SalesTerritoryId = st.SalesTerritoryId
# MAGIC left join account_terr
# MAGIC   on  st.SalesTerritoryId = account_terr.SalesTerritoryId
# MAGIC   and dates.datekey between account_terr.startdate and account_terr.enddate
# MAGIC   and dates.partitioncode = account_terr.partitioncode
# MAGIC left join account_date
# MAGIC   on  dates.datekey between account_date.startdate and account_date.enddate
# MAGIC   and dates.partitioncode = account_date.partitioncode
# MAGIC   and account_terr.execaccountid = account_date.execaccountid
# MAGIC left join cycle_date
# MAGIC   on dates.datekey between cycle_date.startdate and cycle_date.enddate
# MAGIC   and dates.partitioncode = cycle_date.partitioncode
# MAGIC where srep_date.source = 'Cegedim 46 File'
# MAGIC   and ((st.country = 'IT' and st.TerritoryName like '%SV4%') or st.country !='IT')
# MAGIC   and ((st.country = 'NZ' and srep_date.displayname is not null) or st.country !='NZ')
# MAGIC   and dates.datekey >= year(current_date())-5||'0101'
# MAGIC     ) q
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC     ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC     ON              q.execaccountid = rc.customerid
# MAGIC     --and q.source != 'Veeva' --not needed, as this view has only cegedim data
# MAGIC
# MAGIC     LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC     ON              q.SalesRepId = rs.salesrepid
# MAGIC     --and q.source != 'Veeva'  --not needed, as this view has only cegedim data
# MAGIC
# MAGIC 	  LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC     ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY_NEWSPAGE_HC (
# MAGIC   SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   displayname COMMENT 'Name for display in reports etc',
# MAGIC   SalesTerritoryId COMMENT 'Foreign Key to SalesTerritory',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   accountid,
# MAGIC   accountidNumHash,
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   classification,
# MAGIC   sapplanto,
# MAGIC   ExternalId14,
# MAGIC   Status,
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   datekey,
# MAGIC   Date,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661508390')
# MAGIC AS WITH
# MAGIC        dates AS
# MAGIC             (
# MAGIC                 select distinct replace(left(startdate,10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                     where replace(left(startdate,10),'-','') not like '%01'
# MAGIC                  union all
# MAGIC                  (select replace(left(date_add(Date,-1),10),'-','') as datekey, partitioncode
# MAGIC                     from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_dates d
# MAGIC                     cross join trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions
# MAGIC                     where datekey like '%01')
# MAGIC             ),
# MAGIC       srep_date AS
# MAGIC             (
# MAGIC                 SELECT
# MAGIC                    salesrepid
# MAGIC                    ,SalesRepSrcId
# MAGIC                    ,displayname
# MAGIC                    ,salesrepprofile
# MAGIC                    ,country
# MAGIC                    ,source
# MAGIC                    ,partitioncode
# MAGIC                    ,COALESCE(startdate,0) AS startdate
# MAGIC                    ,COALESCE(enddate, 99999999) AS enddate
# MAGIC                    ,IsON_QA_PBI
# MAGIC                    ,IsON_PROD_PBI
# MAGIC                 FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2
# MAGIC             ),
# MAGIC       account_terr AS
# MAGIC             (
# MAGIC                 SELECT execaccountid
# MAGIC                   ,COALESCE(startdate,0) AS startdate
# MAGIC                   ,COALESCE(enddate, 99999999) AS enddate
# MAGIC                   ,salesterritoryid
# MAGIC                   ,partitioncode
# MAGIC                   ,CONCAT(Country, '_', SalesTerritorySrcId) AS territoryname
# MAGIC                 FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_accountterritory_2
# MAGIC             ),
# MAGIC       account_date AS
# MAGIC             (
# MAGIC                 SELECT
# MAGIC                   AccountId
# MAGIC                   , execaccountid
# MAGIC                   , sapplanto
# MAGIC                   , ExternalId14
# MAGIC                   , classification
# MAGIC                   , country
# MAGIC                   , source
# MAGIC                   , partitioncode
# MAGIC                   , Status AS Status
# MAGIC                   , COALESCE(startdate,0) AS startdate
# MAGIC                   , COALESCE(enddate, 99999999) AS enddate
# MAGIC                 FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2
# MAGIC             ),
# MAGIC       uter_date(
# MAGIC                 SELECT
# MAGIC                   a.SalesRepSrcId
# MAGIC                   , a.SalesTerritoryId
# MAGIC                   , a.country
# MAGIC                   , a.source
# MAGIC                   , a.partitioncode
# MAGIC                   , coalesce(a.startdate,0) as startdate
# MAGIC                   , coalesce(a.enddate, 99999999) as enddate
# MAGIC                 from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 a
# MAGIC                 left join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 b
# MAGIC                 on a.SalesTerritoryId = b.SalesTerritoryId and b.isLatest = 'true'
# MAGIC             ),
# MAGIC        cycle_date AS
# MAGIC             (
# MAGIC                 select
# MAGIC                    cycleid,
# MAGIC                    replace(left(startdate,10),'-','') as startdate,
# MAGIC                    replace(left(enddate,10),'-','') as enddate,
# MAGIC                    partitioncode
# MAGIC                  from trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t
# MAGIC                  WHERE Channel = 'Pharmacy'
# MAGIC             )
# MAGIC   select COALESCE(rs.RelatedSalesRepId, q.SalesRepId) AS SalesRepId                                              --knitting change
# MAGIC          , xxhash64(COALESCE(rs.RelatedSalesRepId, q.SalesRepId)) as SalesRepIdNumHash                           --knitting change
# MAGIC          , q.displayname
# MAGIC 	       , COALESCE(ut.salesterritoryid, q.salesterritoryid) AS salesterritoryid                                             --knitting change
# MAGIC          , xxhash64(COALESCE(ut.salesterritoryid, q.SalesTerritoryId)) as SalesTerritoryIdNumHash                     --knitting change
# MAGIC
# MAGIC          , COALESCE(rc.relatedcustomerid, q.accountid) AS accountid                                             --knitting change
# MAGIC          , xxhash64(COALESCE(rc.relatedcustomerid, q.accountid)) as accountidNumHash                             --knitting change
# MAGIC          , COALESCE(rc.relatedcustomerid, q.ExecAccountId) AS execaccountid                                     --knitting change --disclaimer veeva!
# MAGIC          , xxhash64(COALESCE(rc.relatedcustomerid, q.ExecAccountId)) as ExecAccountIdNumHash                     --knitting change --disclaimer veeva!
# MAGIC
# MAGIC
# MAGIC          , q.classification
# MAGIC          , q.sapplanto
# MAGIC          , q.ExternalId14
# MAGIC          , q.Status
# MAGIC          , q.country
# MAGIC          , COALESCE(rp.newPartition, q.PartitionCode) AS PartitionCode
# MAGIC          , q.CycleId
# MAGIC          , q.CycleIdNumHash
# MAGIC          , q.datekey
# MAGIC          , q.Date
# MAGIC          , q.IsON_QA_PBI
# MAGIC          , q.IsON_PROD_PBI
# MAGIC     from
# MAGIC 	(
# MAGIC SELECT
# MAGIC   srep_date.SalesRepId,
# MAGIC   xxhash64(srep_date.SalesRepId) as SalesRepIdNumHash,
# MAGIC   srep_date.displayname,
# MAGIC   uter_date.SalesTerritoryId,
# MAGIC   xxhash64(uter_date.SalesTerritoryId) as SalesTerritoryIdNumHash,
# MAGIC   account_date.accountid,
# MAGIC   xxhash64(account_date.accountid) as accountidNumHash,
# MAGIC   account_date.ExecAccountId,
# MAGIC   xxhash64(account_date.ExecAccountId) as ExecAccountIdNumHash,
# MAGIC   account_date.classification, -- to be removed
# MAGIC   account_date.sapplanto,
# MAGIC   account_date.ExternalId14,
# MAGIC   account_date.Status,
# MAGIC   srep_date.country,
# MAGIC   srep_date.partitioncode,
# MAGIC   cycle_date.CycleId,
# MAGIC   xxhash64(cycle_date.CycleId) as CycleIdNumHash,
# MAGIC   dates.datekey,
# MAGIC   TO_TIMESTAMP(string(dates.datekey), 'yyyyMMdd') AS Date,
# MAGIC   srep_date.IsON_QA_PBI,
# MAGIC   srep_date.IsON_PROD_PBI
# MAGIC FROM dates
# MAGIC LEFT JOIN srep_date
# MAGIC   ON dates.datekey BETWEEN srep_date.startdate AND srep_date.enddate
# MAGIC   AND dates.partitioncode = srep_date.partitioncode
# MAGIC LEFT JOIN uter_date
# MAGIC   ON uter_date.salesrepsrcid = srep_date.salesrepsrcid
# MAGIC   AND dates.partitioncode = uter_date.partitioncode
# MAGIC   AND dates.datekey BETWEEN uter_date.startdate AND uter_date.enddate
# MAGIC LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 AS st
# MAGIC   ON uter_date.SalesTerritoryId = st.SalesTerritoryId
# MAGIC LEFT JOIN account_terr
# MAGIC   ON  st.SalesTerritoryId = account_terr.SalesTerritoryId
# MAGIC   AND dates.datekey BETWEEN account_terr.startdate AND account_terr.enddate
# MAGIC   AND dates.partitioncode = account_terr.partitioncode
# MAGIC LEFT JOIN account_date
# MAGIC   ON  dates.datekey BETWEEN account_date.startdate AND account_date.enddate
# MAGIC   AND dates.partitioncode = account_date.partitioncode
# MAGIC   AND account_terr.execaccountid = account_date.execaccountid
# MAGIC LEFT JOIN cycle_date
# MAGIC   ON dates.datekey BETWEEN cycle_date.startdate and cycle_date.enddate
# MAGIC   AND dates.partitioncode = cycle_date.partitioncode
# MAGIC
# MAGIC WHERE srep_date.source in ('Newspage_HC', 'Newspage_PH')
# MAGIC   AND dates.datekey >= year(current_date())-5||'0101'
# MAGIC                  ) q
# MAGIC
# MAGIC               LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedpartitions AS rp
# MAGIC               ON              q.partitioncode = rp.oldpartition
# MAGIC
# MAGIC               LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedcustomer rc
# MAGIC               ON              q.execaccountid = rc.customerid
# MAGIC               --and q.source != 'Veeva' --not needed, as this view has only universal data
# MAGIC
# MAGIC               LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_relatedrep rs
# MAGIC               ON              q.SalesRepId = rs.salesrepid
# MAGIC               --and q.source != 'Veeva'  --not needed, as this view has only universal data
# MAGIC
# MAGIC 			        LEFT JOIN       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC               ON              ut.salesrepid = rs.salesrepid and ut.IsLatest = 1 and ut.IsCurrent = 1

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_UNIVERSE_HISTORY AS
# MAGIC SELECT * FROM (
# MAGIC SELECT * FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_universe_history_veeva
# MAGIC UNION
# MAGIC SELECT * FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_universe_history_cegedim
# MAGIC UNION
# MAGIC SELECT * FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_universe_history_universal
# MAGIC UNION
# MAGIC SELECT * FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_universe_history_newspage_hc)
# MAGIC where accountid is not null
# MAGIC   --and datekey >= concat(cast(left(CURRENT_TIMESTAMP,4)-2 as int),'0101') -- january 1st two years ago as a earliest date so the universe doesn't swell too much
