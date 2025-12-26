# Databricks notebook source
# MAGIC %md
# MAGIC # Notebook to be deleted?

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesrep_t (
# MAGIC   SalesRepId COMMENT 'Foreign Key to Salesrep or salesrephistory',
# MAGIC   SalesRepIdNumHash,
# MAGIC   SalesRepSrcId,
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Name of data source',
# MAGIC   Channel COMMENT 'Distribution Channel, Pharmacy, Medical, ..',
# MAGIC   Channel_LOV COMMENT 'Local channel for mapping to global values',
# MAGIC   UserName,
# MAGIC   DisplayName,
# MAGIC   SalesRep,
# MAGIC   AreaManager,
# MAGIC   SalesTeamName COMMENT 'Name of Sales Team',
# MAGIC   SalesTeamName_LOV COMMENT 'Local Sales Team Name to be mapped to global values',
# MAGIC   ManualTeamOverride,
# MAGIC   SalesRepProfile COMMENT 'Sales Rep Profile',
# MAGIC   lvl_1,
# MAGIC   lvl_2,
# MAGIC   lvl_3,
# MAGIC   lvl_4,
# MAGIC   lvl_5,
# MAGIC   lvl_6,
# MAGIC   lvl_7,
# MAGIC   lvl_8,
# MAGIC   SalesRepStatus,
# MAGIC   SalesRepStatus_LOV,
# MAGIC   SalesRep_Default_ForIT,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661779719')
# MAGIC AS WITH last_name as (
# MAGIC   select  salesrepid, displayname, username, ManualTeamOverride, ROW_NUMBER() OVER(PARTITION BY salesrepid ORDER BY createddate desc) AS rownum
# MAGIC   from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2
# MAGIC   where displayname is not null
# MAGIC )
# MAGIC SELECT a.SalesRepId
# MAGIC       ,xxhash64(a.SalesRepId) as SalesRepIdNumHash
# MAGIC       ,a.SalesRepSrcId
# MAGIC       ,a.Country
# MAGIC       ,a.Source
# MAGIC       ,a.Channel
# MAGIC       ,a.Channel_LOV
# MAGIC       ,coalesce(a.UserName, last_name.UserName) AS UserName
# MAGIC       ,coalesce(a.DisplayName, last_name.displayname) AS DisplayName
# MAGIC       ,CASE
# MAGIC         WHEN a.source = 'Newspage_PH' THEN hrch_newspage_ph.lvl_2_salesrep
# MAGIC         ELSE
# MAGIC           CASE
# MAGIC             WHEN a.country in ('AT', 'FR', 'NZ', 'PT', 'HU')
# MAGIC               THEN COALESCE(hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep)
# MAGIC             WHEN a.country in ('BE', 'IT', 'KR', 'AU', 'CH', 'ES', 'RO', 'US')
# MAGIC               THEN COALESCE(hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep)
# MAGIC             WHEN a.country in ('DK', 'EE', 'GB', 'LV', 'SA', 'DE')
# MAGIC               THEN COALESCE(hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep)
# MAGIC             WHEN a.country in ('PL')
# MAGIC               THEN COALESCE(hrch.lvl_5_salesrep, hrch_veeva.lvl_5_salesrep, hrch_newspage_ph.lvl_5_salesrep)
# MAGIC             WHEN a.country in ('GR')
# MAGIC               THEN COALESCE(hrch.lvl_7_salesrep, hrch_veeva.lvl_7_salesrep, hrch_newspage_ph.lvl_2_salesrep)
# MAGIC           END
# MAGIC       END AS SalesRep
# MAGIC       ,CASE
# MAGIC         WHEN a.source = 'Newspage_PH' THEN hrch_newspage_ph.lvl_1_salesrep
# MAGIC         ELSE
# MAGIC           CASE
# MAGIC             WHEN a.country in ('HU', 'BE', 'AT','FR','NZ','PT','KR')
# MAGIC               THEN COALESCE(hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep)
# MAGIC             WHEN a.country in ('IT', 'AU', 'CH', 'ES', 'RO', 'US')
# MAGIC               THEN COALESCE(hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep)
# MAGIC             WHEN a.country in ('DK', 'EE', 'GB', 'LV', 'SA', 'DE')
# MAGIC               THEN COALESCE(hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep)
# MAGIC             WHEN a.country in ('LT', 'PL')
# MAGIC               THEN COALESCE(hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep)
# MAGIC             WHEN a.country in ('GR')
# MAGIC               THEN COALESCE(hrch.lvl_6_salesrep, hrch_veeva.lvl_6_salesrep, hrch_newspage_ph.lvl_1_salesrep)
# MAGIC           END
# MAGIC       END AS AreaManager
# MAGIC       ,a.SalesTeamName
# MAGIC       ,a.SalesTeamName_LOV
# MAGIC       ,case when a.DisplayName is null and last_name.displayname is not null then last_name.ManualTeamOverride else a.ManualTeamOverride end as ManualTeamOverride
# MAGIC       ,a.SalesRepProfile
# MAGIC       , COALESCE(hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep) as lvl_1
# MAGIC       , COALESCE(hrch.lvl_2_salesrep, hrch_veeva.lvl_2_salesrep, hrch_newspage_ph.lvl_2_salesrep) as lvl_2
# MAGIC       , COALESCE(hrch.lvl_3_salesrep, hrch_veeva.lvl_3_salesrep, hrch_newspage_ph.lvl_3_salesrep) as lvl_3
# MAGIC       , COALESCE(hrch.lvl_4_salesrep, hrch_veeva.lvl_4_salesrep, hrch_newspage_ph.lvl_4_salesrep) as lvl_4
# MAGIC       , COALESCE(hrch.lvl_5_salesrep, hrch_veeva.lvl_5_salesrep, hrch_newspage_ph.lvl_5_salesrep) as lvl_5
# MAGIC       , COALESCE(hrch.lvl_6_salesrep, hrch_veeva.lvl_6_salesrep, hrch_newspage_ph.lvl_6_salesrep) as lvl_6
# MAGIC       , COALESCE(hrch.lvl_7_salesrep, hrch_veeva.lvl_7_salesrep, hrch_newspage_ph.lvl_7_salesrep) as lvl_7
# MAGIC       , COALESCE(hrch.lvl_8_salesrep, hrch_veeva.lvl_8_salesrep, hrch_newspage_ph.lvl_8_salesrep) as lvl_8
# MAGIC
# MAGIC       ,case when a.DisplayName is null then 'Inactive' else a.SalesRepStatus end as SalesRepStatus
# MAGIC       --,a.SalesRepStatus_LOV
# MAGIC       ,case when a.DisplayName is null then 'EmptyTerritoryNow' else a.SalesRepStatus_LOV end as SalesRepStatus_LOV
# MAGIC       ,case when a.Country = 'IT'
# MAGIC             then case when COALESCE(hrch.lvl_1_salesrep, hrch_veeva.lvl_1_salesrep, hrch_newspage_ph.lvl_1_salesrep) like '%(SV3)%' then 1
# MAGIC                   else 0
# MAGIC                 end
# MAGIC             else 1
# MAGIC       end as SalesRep_Default_ForIT
# MAGIC       ,a.PartitionCode
# MAGIC       ,a.IsON_QA_PBI
# MAGIC       ,a.IsON_PROD_PBI
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2 a
# MAGIC   left join last_name using (SalesRepId)
# MAGIC        --hierarchy for salesrep is taken from salesrep_territory_hierarchy (cegedim)
# MAGIC        LEFT JOIN (SELECT DISTINCT salesrepid, lvl_1_salesrep, lvl_2_salesrep, lvl_3_salesrep, lvl_4_salesrep, lvl_5_salesrep, lvl_6_salesrep, lvl_7_salesrep, lvl_8_salesrep FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy WHERE salesrepid IS NOT null) hrch
# MAGIC        ON a.salesrepid = hrch.salesrepid
# MAGIC        --hierarchy for salesrep is taken from salesrep_hierarchy_veeva (veeva)
# MAGIC        LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_veeva hrch_veeva
# MAGIC        ON a.salesrepid = hrch_veeva.salesrepid
# MAGIC        --hierarchy for salesrep is taken from salesrep_hierarchy_newspage_hp (newspage_ph)
# MAGIC        LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_newspage_ph hrch_newspage_ph
# MAGIC        ON a.salesrepid = hrch_newspage_ph.salesrepid
# MAGIC   where coalesce(last_name.rownum,1) = 1
# MAGIC   and a.islatest = 'true'
# MAGIC   and a.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_account_t (
# MAGIC   AccountId,
# MAGIC   AccountSrcId,
# MAGIC   AccountIdNumHash,
# MAGIC   ExecAccountId,
# MAGIC   ExecAccountSrcId,
# MAGIC   ExecAccountIdNumHash,
# MAGIC   Country,
# MAGIC   Source,
# MAGIC   ExternalId1,
# MAGIC   ExternalId2,
# MAGIC   ExternalId3,
# MAGIC   ExternalId4,
# MAGIC   ExternalId5,
# MAGIC   ExternalId14,
# MAGIC   soldto,
# MAGIC   Name,
# MAGIC   Classification,
# MAGIC   Classification_LOV,
# MAGIC   ClassificationWithOther,
# MAGIC   AccountType,
# MAGIC   AccountType_LOV,
# MAGIC   DegreeOfFreedom,
# MAGIC   DegreeOfFreedom_LOV,
# MAGIC   Status,
# MAGIC   Status_LOV,
# MAGIC   SAPPlanTo,
# MAGIC   ChainName,
# MAGIC   AddressLine1,
# MAGIC   AddressLine2,
# MAGIC   City,
# MAGIC   PostalCode,
# MAGIC   State,
# MAGIC   StartDate,
# MAGIC   EndDate,
# MAGIC   CountryClassificationLOV,
# MAGIC   region,
# MAGIC   Place,
# MAGIC   CatalogueAttribute,
# MAGIC   Channel,
# MAGIC   IMSLandscape,
# MAGIC   LandscapeName,
# MAGIC   Mailing,
# MAGIC   EmpID,
# MAGIC   DebitMandate,
# MAGIC   Wholesale,
# MAGIC   SampleTrack,
# MAGIC   CareService,
# MAGIC   ContractPY,
# MAGIC   ContractTY,
# MAGIC   GoodsPurchase,
# MAGIC   OnlinePlatform,
# MAGIC   CrdtLimitExceeded,
# MAGIC   TradeType,
# MAGIC   VisitFeedback,
# MAGIC   Subclassification,
# MAGIC   LargePurchasingCoop,
# MAGIC   SmallPurchasingCoop,
# MAGIC   WholesaleCoop,
# MAGIC   MarketingCoop,
# MAGIC   RegionalCoop,
# MAGIC   Apochannel,
# MAGIC   AdvtShowcase,
# MAGIC   CounterDisplay,
# MAGIC   CoverageMethod,
# MAGIC   Banner,
# MAGIC   ContractedCust,
# MAGIC   BuyingGroup,
# MAGIC   ChainStoreType,
# MAGIC   LocalArea,
# MAGIC   RBDistrict,
# MAGIC   EmailAddress,
# MAGIC   OwnerName,
# MAGIC   PhoneNumber,
# MAGIC   FaxNumber,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661735627')
# MAGIC AS SELECT AccountId
# MAGIC       ,AccountSrcId
# MAGIC       ,xxhash64(AccountId) as AccountIdNumHash
# MAGIC       ,ExecAccountId
# MAGIC       ,ExecAccountSrcId
# MAGIC       ,xxhash64(ExecAccountId) as ExecAccountIdNumHash
# MAGIC       ,a.Country
# MAGIC       ,a.Source
# MAGIC       ,ExternalId1
# MAGIC       ,ExternalId2
# MAGIC       ,ExternalId3
# MAGIC       ,ExternalId4
# MAGIC       ,ExternalId5
# MAGIC       ,ExternalId14 --ExternalId14
# MAGIC       ,CASE WHEN a.source = 'Newspage_PH' THEN a.SoldTo ELSE ExternalId2 END AS soldto
# MAGIC       ,CASE WHEN a.source = 'Newspage_PH' THEN Name ELSE '(' || Coalesce(ExternalId2, '') || ') ' || Name END AS Name
# MAGIC       ,Classification
# MAGIC       ,Classification_LOV
# MAGIC       ,CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END AS ClassificationWithOther
# MAGIC       ,AccountType
# MAGIC       ,AccountType_LOV
# MAGIC       ,DegreeOfFreedom
# MAGIC       ,DegreeOfFreedom_LOV
# MAGIC       ,Status
# MAGIC       ,Status_LOV
# MAGIC       ,SAPPlanTo
# MAGIC       ,ChainName
# MAGIC       ,AddressLine1
# MAGIC       ,AddressLine2
# MAGIC       ,City
# MAGIC       ,a.PostalCode
# MAGIC       ,State
# MAGIC       , to_date(cast(StartDate as string), "yyyyMMdd") as StartDate
# MAGIC       , to_date(cast(EndDate as string), "yyyyMMdd") as EndDate
# MAGIC       ,a.Country||UPPER(COALESCE(Classification_LOV,'NULL'))||UPPER(Classification) AS CountryClassificationLOV
# MAGIC       ,r.region
# MAGIC       ,a.PostalCode || "," || a.Country as Place
# MAGIC       ,a.CatalogueAttribute
# MAGIC       ,a.Channel
# MAGIC       ,a.IMSLandscape
# MAGIC       ,a.LandscapeName
# MAGIC       ,a.Mailing
# MAGIC       ,a.EmpID
# MAGIC       ,a.DebitMandate
# MAGIC       ,a.Wholesale
# MAGIC       ,a.SampleTrack
# MAGIC       ,a.CareService
# MAGIC       ,a.ContractPY
# MAGIC       ,a.ContractTY
# MAGIC       ,a.GoodsPurchase
# MAGIC       ,a.OnlinePlatform
# MAGIC       ,a.CrdtLimitExceeded
# MAGIC       ,a.TradeType
# MAGIC       ,a.VisitFeedback
# MAGIC       ,a.Subclassification
# MAGIC       ,a.LargePurchasingCoop
# MAGIC       ,a.SmallPurchasingCoop
# MAGIC       ,a.WholesaleCoop
# MAGIC       ,a.MarketingCoop
# MAGIC       ,a.RegionalCoop
# MAGIC       ,a.Apochannel
# MAGIC       ,a.AdvtShowcase
# MAGIC       ,a.CounterDisplay
# MAGIC       ,a.CoverageMethod
# MAGIC       ,a.Banner
# MAGIC       ,a.ContractedCust
# MAGIC       ,a.BuyingGroup
# MAGIC       ,a.ChainStoreType
# MAGIC       ,a.LocalArea
# MAGIC       ,a.RBDistrict
# MAGIC       ,a.EmailAddress
# MAGIC       ,a.OwnerName
# MAGIC       ,a.PhoneNumber
# MAGIC       ,a.FaxNumber
# MAGIC       ,a.PartitionCode
# MAGIC       ,a.IsON_QA_PBI
# MAGIC       ,a.IsON_PROD_PBI
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2 a
# MAGIC          LEFT JOIN (select postalcode, country, region
# MAGIC                     from (
# MAGIC                            select distinct country
# MAGIC                                            , postalcode
# MAGIC                                            , region
# MAGIC                                            , row_number() over (partition by country, postalcode order by postalcode) rn
# MAGIC                                       from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_region
# MAGIC                           ) q
# MAGIC                             where rn = 1) r
# MAGIC              ON a.postalcode = r.postalcode
# MAGIC             AND a.country = r.country
# MAGIC  WHERE IsLatest = 'true'
# MAGIC  and a.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_calltype_t (
# MAGIC   callType COMMENT 'Global list of call types such as Individual',
# MAGIC   calltype_LOV COMMENT 'Local list of call types that need to be mapped to the global values',
# MAGIC   CountryCodeCallTypeLOV,
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661424906')
# MAGIC AS WITH call_type AS (
# MAGIC                    SELECT
# MAGIC                     callType,
# MAGIC                     calltype_LOV,
# MAGIC                     country||calltype_LOV as CountryCodeCallTypeLOV,
# MAGIC                     Country,
# MAGIC                     PartitionCode,
# MAGIC                     IsON_QA_PBI,
# MAGIC                     IsON_PROD_PBI
# MAGIC                   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_call
# MAGIC                   WHERE
# MAGIC                     calldatekey >= year(current_date())-2||'0101'
# MAGIC                     AND source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC                     AND calltype_LOV is not null
# MAGIC                   GROUP BY
# MAGIC                     callType,
# MAGIC                     calltype_LOV,
# MAGIC                     country||calltype_LOV,
# MAGIC                     Country,
# MAGIC                     PartitionCode,
# MAGIC                     IsON_QA_PBI,
# MAGIC                     IsON_PROD_PBI
# MAGIC                   UNION ALL
# MAGIC                   SELECT 'Unknown', 'Unknown', 'XXUnknown', 'XX', '99XX',true,true
# MAGIC         )
# MAGIC SELECT
# MAGIC   a.callType,
# MAGIC   a.calltype_LOV,
# MAGIC   a.CountryCodeCallTypeLOV,
# MAGIC   a.Country,
# MAGIC   a.PartitionCode,
# MAGIC   a.IsON_QA_PBI,
# MAGIC   a.IsON_PROD_PBI
# MAGIC
# MAGIC FROM
# MAGIC   call_type a
# MAGIC   left join
# MAGIC   (
# MAGIC     select
# MAGIC       CountryCodeCallTypeLOV
# MAGIC     from
# MAGIC       call_type
# MAGIC     group by
# MAGIC       CountryCodeCallTypeLOV
# MAGIC     having count(*) >  1
# MAGIC   )b
# MAGIC   on a.CountryCodeCallTypeLOV = b.CountryCodeCallTypeLOV
# MAGIC WHERE
# MAGIC   ((b.CountryCodeCallTypeLOV is null) or (b.CountryCodeCallTypeLOV is not null and a.CallType is not null ))
# MAGIC GROUP BY
# MAGIC   a.callType,
# MAGIC   a.calltype_LOV,
# MAGIC   a.CountryCodeCallTypeLOV,
# MAGIC   a.Country,
# MAGIC   a.PartitionCode,
# MAGIC   a.IsON_QA_PBI,
# MAGIC   a.IsON_PROD_PBI

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_classification_t (
# MAGIC   Country,
# MAGIC   Segment,
# MAGIC   Segment_LOV,
# MAGIC   Segment_UNCL,
# MAGIC   CountrySegmentationLOV,
# MAGIC   ClassificationWithOther,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   Segment_Order,
# MAGIC   ClassificationWithOther_Order,
# MAGIC   Segment_Default,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661424921')
# MAGIC AS SELECT
# MAGIC   Country
# MAGIC   ,UPPER(Classification) AS Segment
# MAGIC   ,UPPER(COALESCE(Classification_LOV,'NULL')) AS Segment_LOV
# MAGIC   ,CASE WHEN UPPER(COALESCE(Classification,'NULL')) = 'UNCLASSIFIED' THEN 'UNCL' ELSE UPPER(COALESCE(Classification,'NULL')) END AS  Segment_UNCL
# MAGIC   ,Country||UPPER(COALESCE(Classification_LOV,'NULL'))||UPPER(Classification) AS CountryClassificationLOV
# MAGIC   ,CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END AS ClassificationWithOther
# MAGIC   ,PartitionCode
# MAGIC   ,CASE
# MAGIC       WHEN UPPER(Classification) = 'VIP' THEN 1
# MAGIC       WHEN LENGTH(Classification) = 1 THEN ASCII(Classification)
# MAGIC       ELSE 999999
# MAGIC   END AS Segment_Order
# MAGIC   ,CASE
# MAGIC       WHEN UPPER(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END) = 'VIP' THEN 1
# MAGIC       WHEN LENGTH(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END) = 1 THEN ASCII(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END)
# MAGIC       ELSE 999999
# MAGIC   END AS ClassificationWithOther_Order
# MAGIC   ,CASE
# MAGIC     WHEN Country = 'DE' and UPPER(Classification) in ('VIP','A','B','C') THEN 1
# MAGIC     WHEN Country <> 'DE'and UPPER(Classification) in ('VIP','A','B','C','D') THEN 1
# MAGIC     ELSE 0
# MAGIC   END AS Segment_Default,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI
# MAGIC FROM
# MAGIC   trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_account_2
# MAGIC WHERE
# MAGIC   IsLatest = 'true'
# MAGIC   and source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC   and (Classification is not null or Classification_LOV is not null)
# MAGIC GROUP BY
# MAGIC   Country
# MAGIC   ,UPPER(Classification)
# MAGIC   ,UPPER(COALESCE(Classification_LOV,'NULL'))
# MAGIC   ,CASE WHEN UPPER(COALESCE(Classification,'NULL')) = 'UNCLASSIFIED' THEN 'UNCL' ELSE UPPER(COALESCE(Classification,'NULL')) END
# MAGIC   ,Country||UPPER(COALESCE(Classification_LOV,'NULL'))||UPPER(Classification)
# MAGIC   ,CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END
# MAGIC   ,PartitionCode
# MAGIC   ,CASE
# MAGIC       WHEN UPPER(Classification) = 'VIP' THEN 1
# MAGIC       WHEN LENGTH(Classification) = 1 THEN ASCII(Classification)
# MAGIC       ELSE 999999
# MAGIC   END
# MAGIC   ,CASE
# MAGIC       WHEN UPPER(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END) = 'VIP' THEN 1
# MAGIC       WHEN LENGTH(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END) = 1 THEN ASCII(CASE WHEN Classification IN ('VIP', 'A', 'B', 'C', 'D') THEN Classification ELSE 'OTHER' END)
# MAGIC       ELSE 999999
# MAGIC   END
# MAGIC   ,CASE
# MAGIC     WHEN Country = 'DE' and UPPER(Classification) in ('VIP','A','B','C') THEN 1
# MAGIC     WHEN Country <> 'DE'and UPPER(Classification) in ('VIP','A','B','C','D') THEN 1
# MAGIC     ELSE 0
# MAGIC   END
# MAGIC   ,IsON_QA_PBI
# MAGIC   ,IsON_PROD_PBI

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_cycle_t (
# MAGIC   CycleId COMMENT 'Integer Call Id taken from CallSrcId',
# MAGIC   CycleIdNumHash,
# MAGIC   CycleName COMMENT 'Name given to the cycle ',
# MAGIC   Channel COMMENT 'Global list of distribution channels such as Modern Trade, Traditional Trade, Drug, Pharmacy, Medical',
# MAGIC   StartDate COMMENT '1st day of Cycle',
# MAGIC   EndDate COMMENT 'Last day of Cycle (Cycles should be consecutive)',
# MAGIC   Status COMMENT 'Active, Inactive',
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   cyclename_ext,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   CycleIndex,
# MAGIC   LatestClosed,
# MAGIC   CyclePeriod,
# MAGIC   Latest2InYear,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661780027')
# MAGIC AS
# MAGIC SELECT
# MAGIC   CycleId,
# MAGIC   CycleIdNumHash,
# MAGIC   CycleName,
# MAGIC   Channel,
# MAGIC   StartDate,
# MAGIC   EndDate,
# MAGIC   Status,
# MAGIC   Country,
# MAGIC   Source,
# MAGIC   cyclename_ext,
# MAGIC   PartitionCode,
# MAGIC   CycleIndex,
# MAGIC   LatestClosed,
# MAGIC   CyclePeriod,
# MAGIC   CASE WHEN CycleIndex >= MAX(CycleIndex) OVER (PARTITION BY country, case when source in ('Cegedim 46 File','Newspage_PH') then 'Newspage_PH' else source end, YEAR(StartDate) order by YEAR(StartDate)) - 1 THEN 1 ELSE 0 END as Latest2InYear,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI
# MAGIC FROM(
# MAGIC   SELECT
# MAGIC     c.CycleId,
# MAGIC     xxhash64(c.CycleId) as CycleIdNumHash,
# MAGIC     c.CycleName,
# MAGIC     c.Channel,
# MAGIC     c.StartDate,
# MAGIC     c.EndDate,
# MAGIC     c.Status,
# MAGIC     c.Country,
# MAGIC     c.Source,
# MAGIC     concat('[',c.Country,'] ',c.CycleName, ' (',concat(left(c.StartDate, 10), ' - ', left(c.EndDate, 10)), ')') as cyclename_ext,
# MAGIC     PartitionCode,
# MAGIC     row_number() OVER(PARTITION BY c.country, case when c.source in ('Cegedim 46 File','Newspage_PH') then 'Newspage_PH' else c.source end, YEAR(c.StartDate) order by c.StartDate) as CycleIndex,
# MAGIC     CASE WHEN ltst.latest_closed = 1 THEN 1 ELSE 0 END as LatestClosed,
# MAGIC     concat(left(c.StartDate, 10), ' - ', left(c.EndDate, 10)) as CyclePeriod,
# MAGIC     c.IsON_QA_PBI,
# MAGIC     c.IsON_PROD_PBI
# MAGIC   FROM
# MAGIC     trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_cycle c
# MAGIC     LEFT JOIN (
# MAGIC          SELECT
# MAGIC             CycleId
# MAGIC             ,row_number() OVER(PARTITION BY country, case when source in ('Cegedim 46 File','Newspage_PH') then 'Newspage_PH' else source end ORDER BY StartDate desc) as latest_closed
# MAGIC         FROM
# MAGIC           trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_cycle
# MAGIC         WHERE
# MAGIC           Status in ('Active', 'Completed')
# MAGIC           AND Channel in ('Pharmacy', 'Both')
# MAGIC           AND CycleName not like '%Detailing'
# MAGIC           AND EndDate < current_timestamp
# MAGIC           AND IsDeleted = False
# MAGIC     )ltst
# MAGIC     ON c.CycleId = ltst.CycleId
# MAGIC   WHERE
# MAGIC     c.Status in ('Active', 'Completed')
# MAGIC     AND c.Channel in ('Pharmacy', 'Both')
# MAGIC     AND c.IsDeleted = False
# MAGIC     AND c.CycleName not like '%Detailing'
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_product_t (
# MAGIC   ExecProductId COMMENT 'Integer Product Id taken from ProductSrcId',
# MAGIC   ExecProductIdNumHash,
# MAGIC   ExternalId2 COMMENT 'Columns for external keys',
# MAGIC   Country COMMENT 'Country Code Used to Partition Data',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   ProductDisplayName COMMENT 'Pharmacy, Pharmacy Chain, Surgery, â€¦',
# MAGIC   ProductDesc COMMENT 'Product description',
# MAGIC   ProductRBCode,
# MAGIC   UnitOfMeasure COMMENT 'Rep, Telesales',
# MAGIC   Brand COMMENT 'Legal Name of Pharmacy',
# MAGIC   Brand_LOV,
# MAGIC   SubBrand COMMENT 'Last Name of Person',
# MAGIC   SubBrand_LOV,
# MAGIC   HandheldDesc,
# MAGIC   ProductStatus COMMENT 'State / County where applicable',
# MAGIC   ProductStatus_LOV COMMENT 'Status of Product or SKU',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   isDisplay,
# MAGIC   isSample,
# MAGIC   ProductTypeCode,
# MAGIC   ProductTypeCode_LOV,
# MAGIC   ProductGroup,
# MAGIC   EANCode,
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1668782530')
# MAGIC AS SELECT e.ExecProductId
# MAGIC       ,xxhash64(e.ExecProductId) as ExecProductIdNumHash
# MAGIC       ,e.ExternalId2--ExternalId2
# MAGIC       ,e.Country
# MAGIC       ,e.Source
# MAGIC       ,e.ProductDisplayName
# MAGIC       ,e.ProductDesc
# MAGIC       ,e.ProductRBCode
# MAGIC       ,e.UnitOfMeasure
# MAGIC       ,e.Brand
# MAGIC       ,e.Brand_LOV
# MAGIC       ,e.SubBrand
# MAGIC       ,e.SubBrand_LOV
# MAGIC       ,e.HandheldDesc
# MAGIC       ,e.ProductStatus
# MAGIC       ,e.ProductStatus_LOV
# MAGIC       ,e.PartitionCode
# MAGIC       ,case when e.isPrimaryDisplay = 1 or e.isSecondaryDisplay = 1 then 1 else 0 end isDisplay
# MAGIC       ,case when e.ProductTypeCode = 'Sample' or e.SubBrand = 'Samples' then 1 else 0 end isSample
# MAGIC       ,e.ProductTypeCode
# MAGIC       ,e.ProductTypeCode_LOV
# MAGIC       ,e.ProductGroup
# MAGIC       ,e.EANCode
# MAGIC       ,e.IsON_QA_PBI
# MAGIC       ,e.IsON_PROD_PBI
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_execproduct as e
# MAGIC   where e.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace view trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_CountryPartitions (
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   Country,
# MAGIC   CountryName)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661424994')
# MAGIC AS select
# MAGIC     a.PartitionCode
# MAGIC     ,b.CountryCode as Country
# MAGIC     ,b.CountryName
# MAGIC   from trinity_dev_domain_sales.sales_pharma_cockpit_gold.mart_partitions a
# MAGIC   inner join trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_country b on a.PartitionColumn1 = b.CountryCode

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_dates (
# MAGIC   DateKey COMMENT 'YYYYMMDD format integerÂ ',
# MAGIC   Date,
# MAGIC   Year COMMENT 'Year',
# MAGIC   YearMonth COMMENT 'Year Month ie 202001',
# MAGIC   Month COMMENT 'January, February, ...',
# MAGIC   MonthName,
# MAGIC   Quarter,
# MAGIC   QuarterName,
# MAGIC   MTD COMMENT 'Month to Date Calculation',
# MAGIC   YTD COMMENT 'Year to date inclusion')
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425007')
# MAGIC AS SELECT DateKey
# MAGIC       ,Date
# MAGIC       ,Year
# MAGIC       ,YearMonth
# MAGIC       ,Month
# MAGIC       ,date_format(Date, "MMM") as MonthName
# MAGIC       ,Quarter
# MAGIC       ,QuarterName
# MAGIC       ,MTD
# MAGIC       ,YTD
# MAGIC   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_dates

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace view trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesterritory_t (
# MAGIC   SalesTerritoryId COMMENT 'Primary Key of Table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   SalesTerritorySrcId,
# MAGIC   TerritoryName COMMENT 'Territory Name',
# MAGIC   Description COMMENT 'Description',
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Name of data source',
# MAGIC   LatestSalesRep,
# MAGIC   LatestSalesRepWithoutTN,
# MAGIC   lvl_1_territory COMMENT 'Territory Name',
# MAGIC   lvl_2_territory,
# MAGIC   lvl_3_territory,
# MAGIC   lvl_4_territory,
# MAGIC   lvl_5_territory,
# MAGIC   lvl_6_territory,
# MAGIC   lvl_7_territory,
# MAGIC   lvl_8_territory,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661780827')
# MAGIC AS (
# MAGIC SELECT SalesTerritoryId
# MAGIC        , xxhash64(SalesTerritoryId) as SalesTerritoryIdNumHash
# MAGIC        , SalesTerritorySrcId
# MAGIC        , TerritoryName
# MAGIC        , Description
# MAGIC        , q.Country
# MAGIC        , q.Source
# MAGIC        , LatestSalesRep
# MAGIC        , LatestSalesRepWithoutTN
# MAGIC        , lvl_1_territory
# MAGIC        , lvl_2_territory
# MAGIC        , lvl_3_territory
# MAGIC        , lvl_4_territory
# MAGIC        , lvl_5_territory
# MAGIC        , lvl_6_territory
# MAGIC        , lvl_7_territory
# MAGIC        , lvl_8_territory
# MAGIC        , PartitionCode
# MAGIC        , IsON_QA_PBI
# MAGIC        , IsON_PROD_PBI
# MAGIC
# MAGIC FROM (
# MAGIC                 SELECT  s.SalesTerritoryId
# MAGIC                       , s.SalesTerritorySrcId
# MAGIC                       , s.TerritoryName
# MAGIC                       , s.Description
# MAGIC                       , s.Country
# MAGIC                       , s.Source
# MAGIC                       , concat('[',coalesce(s.TerritoryName,''),'] ',coalesce(sr.displayname,'')) as LatestSalesRep
# MAGIC                       , coalesce(sr.displayname,'') as LatestSalesRepWithoutTN
# MAGIC                       , hrch.lvl_1_territory
# MAGIC                       , hrch.lvl_2_territory
# MAGIC                       , hrch.lvl_3_territory
# MAGIC                       , hrch.lvl_4_territory
# MAGIC                       , hrch.lvl_5_territory
# MAGIC                       , hrch.lvl_6_territory
# MAGIC                       , hrch.lvl_7_territory
# MAGIC                       , hrch.lvl_8_territory
# MAGIC                       , s.PartitionCode
# MAGIC                       , ROW_NUMBER() OVER (PARTITION BY s.SalesTerritoryId ORDER BY ut.EndDate DESC, ut.StartDate DESC) groupBySalesTerritory
# MAGIC                       , s.IsON_QA_PBI
# MAGIC                       , s.IsON_PROD_PBI
# MAGIC                   FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 s
# MAGIC                        LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC                         ON s.salesterritoryid = ut.salesterritoryid
# MAGIC                                  LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_2 sr
# MAGIC                                   ON sr.salesrepid = ut.salesrepid
# MAGIC                        LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_knitted hrch
# MAGIC                               ON s.SalesTerritoryId = hrch.SalesTerritoryId
# MAGIC                   where territoryname is not null
# MAGIC                     and ((s.country = 'ES' and s.Description like '%ES-HC-FARMACIA %') or s.country != 'ES') -- spain specific condition
# MAGIC                     and s.IsLatest = 'true'
# MAGIC                     and ut.IsLatest = 'true'
# MAGIC                     and sr.IsLatest = 'true'
# MAGIC                     --and ut.EndDate >= date_format(current_date(), 'yMMdd')
# MAGIC                     and s.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC                 UNION
# MAGIC                SELECT  --SalesTerritiores where there is no corresponding UserTerritories (SalesTerritory without SalesRep)
# MAGIC                    s.SalesTerritoryId
# MAGIC                   , s.SalesTerritorySrcId
# MAGIC                   , s.TerritoryName
# MAGIC                   , s.Description
# MAGIC                   , s.Country
# MAGIC                   , s.Source
# MAGIC                   , concat('[',coalesce(s.TerritoryName,''),'] ','') as LatestSalesRep
# MAGIC                   , '' as LatestSalesRepWithoutTN
# MAGIC                   , hrch.lvl_1_territory
# MAGIC                   , hrch.lvl_2_territory
# MAGIC                   , hrch.lvl_3_territory
# MAGIC                   , hrch.lvl_4_territory
# MAGIC                   , hrch.lvl_5_territory
# MAGIC                   , hrch.lvl_6_territory
# MAGIC                   , hrch.lvl_7_territory
# MAGIC                   , hrch.lvl_8_territory
# MAGIC                   , s.PartitionCode
# MAGIC                   , ROW_NUMBER() OVER (PARTITION BY s.SalesTerritoryId ORDER BY ut.EndDate DESC, ut.StartDate DESC) groupBySalesTerritory
# MAGIC                   , s.IsON_QA_PBI
# MAGIC                   , s.IsON_PROD_PBI
# MAGIC                 FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesterritory_2 s
# MAGIC                    LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_userterritory_2 ut
# MAGIC                     ON s.salesterritoryid = ut.salesterritoryid
# MAGIC                    LEFT JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_knitted hrch
# MAGIC                           ON s.SalesTerritoryId = hrch.SalesTerritoryId
# MAGIC                    JOIN trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t fc
# MAGIC                    ON s.SalesTerritoryId = fc.SalesTerritoryId
# MAGIC                 where territoryname is not null
# MAGIC                 and ((s.country = 'ES' and s.Description like '%ES-HC-FARMACIA %') or s.country != 'ES') -- spain specific condition
# MAGIC                 and s.IsLatest = 'true'
# MAGIC                 and ut.salesterritoryid is null
# MAGIC                 and s.country in ('GR','IT')
# MAGIC                 and s.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')
# MAGIC                 ) q
# MAGIC where groupBySalesTerritory = 1
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_latestsalesterritory_t (
# MAGIC   ExecAccountId COMMENT 'Foreign key to account table',
# MAGIC   ExecAccountIdNumHash,
# MAGIC   SalesTerritoryId COMMENT 'Primary Key of Table',
# MAGIC   SalesTerritoryIdNumHash,
# MAGIC   TerritoryName COMMENT 'Territory Name',
# MAGIC   Description COMMENT 'Description',
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Name of data source',
# MAGIC   LatestSalesRep,
# MAGIC   LatestSalesRepWithoutTN,
# MAGIC   lvl_1_territory COMMENT 'Territory Name',
# MAGIC   lvl_2_territory,
# MAGIC   lvl_3_territory,
# MAGIC   lvl_4_territory,
# MAGIC   lvl_5_territory,
# MAGIC   lvl_6_territory,
# MAGIC   lvl_7_territory,
# MAGIC   lvl_8_territory,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661782267')
# MAGIC AS (
# MAGIC SELECT
# MAGIC     ExecAccountId
# MAGIC     ,xxhash64(ExecAccountId) as ExecAccountIdNumHash
# MAGIC    , SalesTerritoryId
# MAGIC    , xxhash64(SalesTerritoryId) as SalesTerritoryIdNumHash
# MAGIC    , TerritoryName
# MAGIC    , Description
# MAGIC    , w.Country
# MAGIC    , w.Source
# MAGIC    , LatestSalesRep
# MAGIC    , LatestSalesRepWithoutTN
# MAGIC    , lvl_1_territory
# MAGIC    , lvl_2_territory
# MAGIC    , lvl_3_territory
# MAGIC    , lvl_4_territory
# MAGIC    , lvl_5_territory
# MAGIC    , lvl_6_territory
# MAGIC    , lvl_7_territory
# MAGIC    , lvl_8_territory
# MAGIC    , PartitionCode
# MAGIC    , IsON_QA_PBI
# MAGIC    , IsON_PROD_PBI
# MAGIC   FROM
# MAGIC     (
# MAGIC     SELECT
# MAGIC         a.ExecAccountId,
# MAGIC         a.SalesTerritorySrcId,
# MAGIC         b.*,
# MAGIC         row_number() over (partition by a.ExecAccountId order by a.EndDate desc,
# MAGIC         CASE
# MAGIC           WHEN TerritoryName = lvl_8_territory THEN 8
# MAGIC           WHEN TerritoryName = lvl_7_territory THEN 7
# MAGIC           WHEN TerritoryName = lvl_6_territory THEN 6
# MAGIC           WHEN TerritoryName = lvl_5_territory THEN 5
# MAGIC           WHEN TerritoryName = lvl_4_territory THEN 4
# MAGIC           WHEN TerritoryName = lvl_3_territory THEN 3
# MAGIC           WHEN TerritoryName = lvl_2_territory THEN 2
# MAGIC           WHEN TerritoryName = lvl_1_territory THEN 1
# MAGIC         END desc
# MAGIC         ) as ROWMUM
# MAGIC     FROM
# MAGIC       trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_accountterritory_2 a
# MAGIC       join trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_salesterritory_t b
# MAGIC       on a.SalesTerritoryId = b.SalesTerritoryId
# MAGIC     WHERE
# MAGIC       a.isLatest = 'true'
# MAGIC       and a.country in ('GR','IT','GB','DE')
# MAGIC   )w
# MAGIC WHERE
# MAGIC   ROWMUM = 1
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_presentation_t (
# MAGIC   presentationid COMMENT 'Foreign Key to Presentation Table',
# MAGIC   presentationidNumHash,
# MAGIC   presentationname COMMENT 'Presentation or Detailing Aid Name',
# MAGIC   Brand_LOV,
# MAGIC   Brand,
# MAGIC   source COMMENT 'Source System from which the record was acquired',
# MAGIC   country COMMENT '2 Digit ISO Country Code',
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1701960208')
# MAGIC AS select
# MAGIC    pr.presentationid
# MAGIC   , xxhash64(pr.presentationid) as presentationidNumHash
# MAGIC   , pr.presentationname
# MAGIC
# MAGIC   , pr.Brand_LOV
# MAGIC   , pr.Brand
# MAGIC   , pr.source
# MAGIC   , pr.country
# MAGIC   , pr.PartitionCode
# MAGIC   , pr.IsON_QA_PBI
# MAGIC   , pr.IsON_PROD_PBI
# MAGIC   from trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_presentation pr
# MAGIC   where pr.source not in ('Veeva_IFCN_LATAM','Veeva_IFCN_NA')

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_distributor_t (
# MAGIC   DistributorId COMMENT 'Composite Key = Source + _ + ExecAccountSrcId',
# MAGIC   DistributorIdNumHash,
# MAGIC   Country COMMENT '2 Digit ISO Country Code',
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   DistributorName COMMENT 'Columns for external keys',
# MAGIC   WholeSalerId,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425062')
# MAGIC AS SELECT DistributorId
# MAGIC        , xxhash64(DistributorId) as DistributorIdNumHash
# MAGIC        , Country
# MAGIC        , Source
# MAGIC        , DistributorName
# MAGIC        , CASE WHEN Source = 'Cegedim 46 File' THEN DistributorSrcId END WholeSalerId
# MAGIC        , PartitionCode
# MAGIC        , IsON_QA_PBI
# MAGIC        , IsON_PROD_PBI
# MAGIC FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_distributor

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE VIEW trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_route_t (
# MAGIC   RouteId COMMENT 'Integer RouteId',
# MAGIC   RouteIdNumHash,
# MAGIC   RouteName,
# MAGIC   Source COMMENT 'Source of Data',
# MAGIC   Country,
# MAGIC   SalesRepId COMMENT 'Foreign Key to SalesRep',
# MAGIC   RouteType,
# MAGIC   RouteType_LOV,
# MAGIC   Channel,
# MAGIC   Channel_LOV,
# MAGIC   Status COMMENT 'Active, Inactive',
# MAGIC   Status_LOV,
# MAGIC   PartitionCode COMMENT 'Partition Code used to partition data in to files',
# MAGIC   IsON_QA_PBI,
# MAGIC   IsON_PROD_PBI)
# MAGIC TBLPROPERTIES (
# MAGIC   'transient_lastDdlTime' = '1661425075')
# MAGIC AS SELECT
# MAGIC   r.RouteId,
# MAGIC   xxhash64(r.RouteId) as RouteIdNumHash,
# MAGIC   r.RouteName,
# MAGIC   r.Source,
# MAGIC   r.Country,
# MAGIC   r.SalesRepId,
# MAGIC   r.RouteType,
# MAGIC   r.RouteType_LOV,
# MAGIC   r.Channel,
# MAGIC   r.Channel_LOV,
# MAGIC   r.Status,
# MAGIC   r.Status_LOV,
# MAGIC   r.PartitionCode,
# MAGIC   r.IsON_QA_PBI,
# MAGIC   r.IsON_PROD_PBI
# MAGIC FROM trinity_dev_domain_sales.sales_pharma_cockpit_gold.gold_views_route r
# MAGIC GROUP BY
# MAGIC   r.RouteId,
# MAGIC   xxhash64(r.RouteId),
# MAGIC   r.RouteName,
# MAGIC   r.Source,
# MAGIC   r.Country,
# MAGIC   r.SalesRepId,
# MAGIC   r.RouteType,
# MAGIC   r.RouteType_LOV,
# MAGIC   r.Channel,
# MAGIC   r.Channel_LOV,
# MAGIC   r.Status,
# MAGIC   r.Status_LOV,
# MAGIC   r.PartitionCode,
# MAGIC   r.IsON_QA_PBI,
# MAGIC   r.IsON_PROD_PBI
