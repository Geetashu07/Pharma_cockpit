create or replace temporary view knitting_DE  as (
select * from (
select distinct nwspg.salesrepid as salesrepid_nwspg
                , nwspg.salesrepsrcid as salesrepsrcid_nwspg
                , nwspg.PartitionCode as PartitionCode_nwspg
                , cgdm.salesrepid as salesrepid_cgdm
                , cgdm.externalid as externalid_cgdm
                , cgdm.salesrepsrcid as salesrepsrcid_cgdm
                , cgdm.PartitionCode as PartitionCode_cgdm
                , unvrsl.SalesRepId as SalesRepId_unvrsl
                , unvrsl.salesrepsrcid as salesrepsrcid_unvrsl
                , unvrsl.PartitionCode as PartitionCode_unvrsl
                , nwspg.country
                , nwspg.source
                , CASE WHEN nwspg.salesrepsrcid LIKE 'X%' THEN CONCAT('EMP',CAST(SUBSTR(nwspg.salesrepsrcid, 2) + 1000 AS INT ))
                       WHEN nwspg.salesrepsrcid LIKE '0%' THEN CONCAT('EMP',CAST(SUBSTR(nwspg.salesrepsrcid, 1) AS INT ))
                       ELSE CONCAT('EMP', nwspg.salesrepsrcid)
                 END AS NEWSALESREPSRCID
  from $environment.sales_pharma_cockpit_gold.gold_views_salesrep_2 nwspg
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_salesrep_2 
                   where country = 'DE'
                     and source = 'Cegedim 46 File'
                     and iscurrent = 'true') cgdm
              ON nwspg.SalesRepSrcId = substr(cgdm.externalid, 4)
              OR cast(nwspg.SalesRepSrcId AS INT)= substr(cgdm.externalid, 4)
              OR substr(nwspg.SalesRepSrcId, 2) = substr(cgdm.externalid, 6) 
              OR substr(nwspg.SalesRepSrcId, 2) = substr(cgdm.externalid, 4)
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_salesrep_2 
                   where country = 'DE'
                     and source = 'Universal') unvrsl
                 ON nwspg.SalesRepSrcId = substr(unvrsl.SalesRepSrcId,4)
                 OR cast(nwspg.SalesRepSrcId AS INT)= substr(unvrsl.SalesRepSrcId,4)
                 OR substr(nwspg.SalesRepSrcId, 2) = substr(unvrsl.SalesRepSrcId, 6) 
                 OR substr(nwspg.SalesRepSrcId, 2) = substr(unvrsl.SalesRepSrcId, 4)
 where nwspg.country = 'DE' 
   and nwspg.source = 'Newspage_PH'
   and nwspg.iscurrent = 'true'
   and nwspg.SalesRepSrcId  not like 'S%'
   and cgdm.externalid = unvrsl.salesrepsrcid
   --and nwspg.salesrepsrcid = substr(cgdm.externalid, 4)
) q
where externalid_cgdm = NEWSALESREPSRCID
);

create or replace temporary view knitting_DE_final as 
select salesrepid_nwspg AS  RelatedSalesRepId
       , salesrepsrcid_nwspg AS  RelatedSalesRepSrcId
       , salesrepid_cgdm AS SalesRepId
       , salesrepsrcid_cgdm AS SalesRepSrcId
       , country 
       , 'Cegedim' AS Source
       , 'Cegedim to Newspage' AS RelationshipType
       , 0 AS IsManualMap
       , 1 as IsAutomatedMap
       , 1 as Active
       , NULL AS Isdeleted
       , PartitionCode_nwspg AS PartitionCodeRelated
       , PartitionCode_cgdm AS PartitionCode
       , NULL AS DQ
       , NULL AS DQR 
from knitting_DE
UNION ALL
select salesrepid_nwspg AS RelatedSalesRepId
       , salesrepsrcid_nwspg AS RelatedSalesRepSrcId
       , SalesRepId_unvrsl AS SalesRepId
       , salesrepsrcid_unvrsl AS SalesRepSrcId
       , country
       , 'Universal' AS Source
       , 'Universal to Newspage' AS RelationshipType
       , 0 AS IsManualMap
       , 1 as IsAutomatedMap
       , 1 as Active
       , NULL AS Isdeleted
       , PartitionCode_nwspg AS PartitionCodeRelated
       , PartitionCode_unvrsl AS PartitionCode
       , NULL AS DQ
       , NULL AS DQR 
  from knitting_DE;

  MERGE INTO $environment.sales_pharma_cockpit_gold.mart_relatedrep AS TGT
USING knitting_DE_final AS SRC
ON TGT.SalesRepId = SRC.SalesRepId
WHEN MATCHED THEN UPDATE SET 
 TGT.SalesRepId = SRC.SalesRepId
, TGT.SalesRepSrcId = SRC.SalesRepSrcId
, TGT.RelatedSalesRepId = SRC.RelatedSalesRepId
, TGT.RelatedSalesRepSrcId = SRC.RelatedSalesRepSrcId
, TGT.Country = SRC.Country
, TGT.Source = SRC.Source
, TGT.RelationshipType = SRC.RelationshipType
, TGT.IsManualMap  = SRC.IsManualMap
, TGT.IsAutomatedMap = SRC.IsAutomatedMap
, TGT.Active  = SRC.Active
, TGT.Isdeleted  = SRC.Isdeleted
, TGT.PartitionCode  = SRC.PartitionCode
, TGT.PartitionCodeRelated = SRC.PartitionCodeRelated
, TGT.DQ  = SRC.DQ
, TGT.DQR = SRC.DQR
WHEN NOT MATCHED 
AND
SRC.SalesRepId is not null
THEN INSERT
(
TGT.SalesRepId
, TGT.SalesRepSrcId
, TGT.RelatedSalesRepId
, TGT.RelatedSalesRepSrcId
, TGT.Country
, TGT.Source
, TGT.RelationshipType
, TGT.IsManualMap 
, TGT.IsAutomatedMap
, TGT.Active 
, TGT.Isdeleted 
, TGT.PartitionCode 
, TGT.PartitionCodeRelated
, TGT.DQ 
, TGT.DQR
)
VALUES
(
SRC.SalesRepId
, SRC.SalesRepSrcId
, SRC.RelatedSalesRepId
, SRC.RelatedSalesRepSrcId
, SRC.Country
, SRC.Source
, SRC.RelationshipType
, SRC.IsManualMap 
, SRC.IsAutomatedMap
, SRC.Active 
, SRC.Isdeleted 
, SRC.PartitionCode 
, SRC.PartitionCodeRelated
, SRC.DQ 
, SRC.DQR
);

create or replace temporary view knitting_DE_customer  as (
select * from (
select distinct nwspg.accountid as customerid_nwspg
                , nwspg.accountsrcid as customersrcid_nwspg
                , nwspg.PartitionCode as PartitionCode_nwspg
                , cgdm.accountid as customerid_cgdm
                , cgdm.accountsrcid as customersrcid_cgdm
                , cgdm.PartitionCode as PartitionCode_cgdm
                , unvrsl.accountId as customerId_unvrsl
                , unvrsl.accountsrcid as customersrcid_unvrsl
                , unvrsl.PartitionCode as PartitionCode_unvrsl
                , nwspg.country
                , nwspg.source
  from $environment.sales_pharma_cockpit_gold.gold_views_account_2 nwspg
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_account_2
                   where country = 'DE'
                     and source = 'Cegedim 46 File'
                     and iscurrent = 'true') cgdm
              ON nwspg.accountSrcId = cgdm.externalid1
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_account_2
                   where country = 'DE'
                     and source = 'Universal') unvrsl
                 ON nwspg.accountSrcId = CONCAT('WDE', unvrsl.accountSrcId)
 where nwspg.country = 'DE' 
   and nwspg.source = 'Newspage_PH'
) q
);

create or replace temporary view knitting_DE_final_customer as 
select customerid_nwspg AS  RelatedCustomerId
       , customersrcid_nwspg AS  RelatedcustomerSrcId
       , customerid_cgdm AS customerId
       , customersrcid_cgdm AS customersrcId
       , country 
       , 'Cegedim 46 File' AS Source
       , 'Cegedim to Newspage' AS RelationshipType
       , 0 AS IsManualMap
       , 1 as IsAutomatedMap
       , current_date() AS ETLDate
       , NULL AS Isdeleted
       , NULL AS LastModifiedDate
       , NULL AS SourceFile
       , PartitionCode_cgdm AS PartitionCode
       , PartitionCode_nwspg AS PartitionCodeRelated
       , NULL AS DQ
       , NULL AS DQR 
from knitting_DE_customer
where customerid_cgdm is not null
UNION ALL
select customerid_nwspg AS RelatedCustomerId
       , customersrcid_nwspg AS RelatedcustomerSrcId
       , customerId_unvrsl AS customerId
       , customersrcid_unvrsl AS customersrcId
       , country
       , 'Universal' AS Source
       , 'Universal to Newspage' AS RelationshipType
       , 0 AS IsManualMap
       , 1 as IsAutomatedMap
       , current_date() AS ETLDate
       , NULL AS Isdeleted
       , NULL AS LastModifiedDate
       , NULL AS SourceFile
       , PartitionCode_unvrsl AS PartitionCode
       , PartitionCode_nwspg AS PartitionCodeRelated
       , NULL AS DQ
       , NULL AS DQR 
  from knitting_DE_customer
  where customerid_unvrsl is not null;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_relatedcustomer AS TGT
USING knitting_DE_final_customer AS SRC
  ON TGT.CustomerId = SRC.CustomerId
WHEN MATCHED THEN UPDATE SET 
TGT.CustomerId = SRC.CustomerId
, TGT.CustomerSrcId = SRC.CustomerSrcId
, TGT.RelatedCustomerId = SRC.RelatedCustomerId
, TGT.RelatedCustomerSrcId = SRC.RelatedCustomerSrcId
, TGT.Country = SRC.Country
, TGT.Source = SRC.Source
, TGT.RelationshipType = SRC.RelationshipType
, TGT.IsManualMap = SRC.IsManualMap
, TGT.IsAutomatedMap = SRC.IsAutomatedMap
, TGT.ETLDate = SRC.ETLDate
, TGT.IsDeleted = SRC.IsDeleted
, TGT.LastModifiedDate = SRC.LastModifiedDate
, TGT.SourceFile = SRC.SourceFile
, TGT.PartitionCode = SRC.PartitionCode
, TGT.PartitionCodeRelated = SRC.PartitionCodeRelated
, TGT.DQ = SRC.DQ
, TGT.DQR = SRC.DQR
WHEN NOT MATCHED 
THEN INSERT
(
TGT.CustomerId
, TGT.CustomerSrcId
, TGT.RelatedCustomerId
, TGT.RelatedCustomerSrcId
, TGT.Country
, TGT.Source
, TGT.RelationshipType
, TGT.IsManualMap
, TGT.IsAutomatedMap
, TGT.ETLDate
, TGT.IsDeleted
, TGT.LastModifiedDate
, TGT.SourceFile
, TGT.PartitionCode
, TGT.PartitionCodeRelated
, TGT.DQ
, TGT.DQR
)
VALUES
(
SRC.CustomerId
, SRC.CustomerSrcId
, SRC.RelatedCustomerId
, SRC.RelatedCustomerSrcId
, SRC.Country
, SRC.Source
, SRC.RelationshipType
, SRC.IsManualMap
, SRC.IsAutomatedMap
, SRC.ETLDate
, SRC.IsDeleted
, SRC.LastModifiedDate
, SRC.SourceFile
, SRC.PartitionCode
, SRC.PartitionCodeRelated
, SRC.DQ
, SRC.DQR
);

create or replace temporary view knitting_DE_product  as (
select * from (
select distinct nwspg.execproductid as execproductid_nwspg
                , nwspg.execproductsrcid as execproductsrcid_nwspg
                , nwspg.PartitionCode as PartitionCode_nwspg
                , cgdm.execproductid as execproductid_cgdm
                , cgdm.execproductsrcid as execproductsrcid_cgdm
                , cgdm.PartitionCode as PartitionCode_cgdm
                , unvrsl.execproductid as execproductid_unvrsl
                , unvrsl.execproductsrcid as execproductsrcid_unvrsl
                , unvrsl.PartitionCode as PartitionCode_unvrsl
                , nwspg.country
                , nwspg.source
  from $environment.sales_pharma_cockpit_gold.gold_views_execproduct nwspg
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_execproduct
                   where country = 'DE'
                     and source = 'Cegedim 46 File'
                  ) cgdm
              ON nwspg.ProductRBCode = cgdm.ProductRBCode
       LEFT JOIN (select * 
                    from $environment.sales_pharma_cockpit_gold.gold_views_execproduct
                   where country = 'DE'
                     and source = 'Universal') unvrsl
                 ON nwspg.ProductRBCode = unvrsl.ProductRBCode
 where nwspg.country = 'DE' 
   and nwspg.source = 'Newspage_PH'
   --and nwspg.iscurrent = 'true'
) q
);

create or replace temporary view knitting_DE_final_product as 
select execproductid_nwspg AS  RelatedProductId
       , execproductsrcid_nwspg AS  RelatedProductSrcId
       , execproductid_cgdm AS ProductId
       , execproductsrcid_cgdm AS ProductSrcId
        , 'Local Product Map' AS ProductRelationshipType
        , 1 AS IsAutomatedMap
        , 0 AS IsManualMap
        , 0 AS IgnoreMap
        , Country
        , Source
        , Current_timestamp AS ETLDate
        , 0 AS IsDeleted
        ,Current_timestamp AS LastModifiedDate
        , null AS SourceFile
        , PartitionCode_cgdm AS partitioncode
        , PartitionCode_nwspg AS partitioncodeRelated
        , null AS DQ
        , null AS DQR
from knitting_DE_product
WHERE execproductid_cgdm is not null
UNION ALL
select execproductid_nwspg AS  RelatedProductId
       , execproductsrcid_nwspg AS  RelatedProductSrcId
       , execproductid_unvrsl AS ProductId
       , execproductsrcid_unvrsl AS ProductSrcId
        , 'Local Product Map' AS ProductRelationshipType
        , 1 AS IsAutomatedMap
        , 0 AS IsManualMap
        , 0 AS IgnoreMap
        , Country
        , Source
        , Current_timestamp AS ETLDate
        , 0 AS IsDeleted
        ,Current_timestamp AS LastModifiedDate
        , null AS SourceFile
        , PartitionCode_unvrsl AS partitioncode
        , PartitionCode_nwspg AS partitioncodeRelated
        , null AS DQ
        , null AS DQR
  from knitting_DE_product
  WHERE execproductid_unvrsl is not null;


  MERGE INTO $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct AS TGT
USING knitting_DE_final_product AS SRC
  ON TGT.ProductId = SRC.ProductId
WHEN MATCHED THEN UPDATE SET 
TGT.ProductId = SRC.ProductId
, TGT.ProductSrcId = SRC.ProductSrcId
, TGT.RelatedProductId = SRC.RelatedProductId
, TGT.RelatedProductSrcId = SRC.RelatedProductSrcId
, TGT.ProductRelationshipType = SRC.ProductRelationshipType
, TGT.IsAutomatedMap = SRC.IsAutomatedMap
, TGT.IsManualMap = SRC.IsManualMap
, TGT.IgnoreMap = SRC.IgnoreMap
, TGT.Country = SRC.Country
, TGT.Source = SRC.Source
, TGT.ETLDate = SRC.ETLDate
, TGT.IsDeleted = SRC.IsDeleted
, TGT.LastModifiedDate = SRC.LastModifiedDate
, TGT.SourceFile = SRC.SourceFile
, TGT.PartitionCode = SRC.PartitionCode
, TGT.PartitionCodeRelated = SRC.PartitionCodeRelated
, TGT.DQ = SRC.DQ
, TGT.DQR = SRC.DQR
WHEN NOT MATCHED 
AND
SRC.ProductId is not null
THEN INSERT
(
TGT.ProductId
, TGT.ProductSrcId
, TGT.RelatedProductId
, TGT.RelatedProductSrcId
, TGT.ProductRelationshipType
, TGT.IsAutomatedMap
, TGT.IsManualMap
, TGT.IgnoreMap
, TGT.Country
, TGT.Source
, TGT.ETLDate
, TGT.IsDeleted
, TGT.LastModifiedDate
, TGT.SourceFile
, TGT.PartitionCode
, TGT.PartitionCodeRelated 
, TGT.DQ
, TGT.DQR
)
VALUES
(
SRC.ProductId
, SRC.ProductSrcId
, SRC.RelatedProductId
, SRC.RelatedProductSrcId
, SRC.ProductRelationshipType
, SRC.IsAutomatedMap
, SRC.IsManualMap
, SRC.IgnoreMap
, SRC.Country
, SRC.Source
, SRC.ETLDate
, SRC.IsDeleted
, SRC.LastModifiedDate
, SRC.SourceFile
, SRC.PartitionCode
, SRC.PartitionCodeRelated 
, SRC.DQ
, SRC.DQR
);