create or replace temporary view first_deduplicate_knitting
as 
select 
AccountId
,AccountSrcId
,ExecAccountId
,ExecAccountSrcId
,StartDate
,EndDate
,IsLatest
,IsCurrent
,ManualMapId
,intelligentMapId
,intelligentMapLastUpd
,StraightThroughMapId
,ExternalId1
,ExternalId2
,ExternalId3
,ExternalId4
,ExternalId5
,ExternalId14
,SoldTo
,DegreeOfFreedom
,OnekeyId
,AccountType
,AccountType_LOV
,AccountSubType
,TotalBirthsAnnually
,TotalPretermBirthsAnnually
,TotalTermBirthsAnnually
,PercentBFforTotalBirth
,PercentFFforTotalBirth
,Classification
,Classification_LOV
,SAPPlanTo
,Status
,Status_LOV
,Name
,ChainName
,BuildingName
,AddressLine1
,AddressLine2
,AddressLine3
,City
,Brick
,PostalCode
,CoverageMethod
,OrderProcedure
,State
,Region
,Longitude
,Latitude
, Website
, Phone
, Contract
, ContractStartDate
, ContractStatus
, Country
, Source
, IsDeleted
, CreatedDate
, LastModifiedDate
, ETLDate
, SourceFile
, HashKey
, PartitionCode
from (

select row_numbeR() over (partition by accountid, externalid1 order by accountid, externalid1) rn, *   from $environment.sales_pharma_cockpit_gold.gold_views_account_2
where source = 'Cegedim 46 File'
and country = 'IT'
)q where rn = 1;

create or replace temporary view mapping_manual
as 
SELECT AccountId
       , AccountSrcId
       , Status
       , source
       , country
       , Execmap 
       , AccountSrcIdRelated 
       , PartitionCode
       , PartitionCodeRelated

 from (
select row_number() over (partition by CEG.accountid order by CEG.EndDate DESC) rn
       , CEG.AccountId
       , CEG.AccountSrcId
       , CEG.Status
       , CEG.source
       , CEG.country
       , NP.AccountId as Execmap 
       , NP.AccountSrcId AS AccountSrcIdRelated
       , CEG.PartitionCode
       , NP.PartitionCode AS PartitionCodeRelated 
  from $environment.sales_pharma_cockpit_gold.gold_views_account_2 NP
       INNER JOIN first_deduplicate_knitting CEG
       ON CEG.externalid1 = NP.externalid5
 WHERE NP.source = 'Newspage_PH'
   AND NP.country = 'IT'
   AND CEG.source = 'Cegedim 46 File'
   AND CEG.country = 'IT'
)q where rn = 1;



create or replace temporary view second_set_after_manual_knitting
as
select *
  from first_deduplicate_knitting 
 where externalid1 not in (select distinct externalid1 
                             from $environment.sales_pharma_cockpit_gold.gold_views_account_2 
                            where accountid in (select accountid 
                                                from mapping_manual));

create or replace temporary view POSCODE_mapping
as 
SELECT AccountId
       , AccountSrcId
       , Status
       , source
       , country
       , Execmap 
       , AccountSrcIdRelated 
       , PartitionCode
       , PartitionCodeRelated

 from (
select row_number() over (partition by CEG.accountid order by CEG.EndDate DESC) rn
       , CEG.AccountId
       , CEG.AccountSrcId
       , CEG.Status
       , CEG.source
       , CEG.country
       , NP.AccountId as Execmap 
       , NP.AccountSrcId AS AccountSrcIdRelated
       , CEG.PartitionCode
       , NP.PartitionCode AS PartitionCodeRelated 
  FROM second_set_after_manual_knitting CEG
       INNER JOIN $environment.sales_pharma_cockpit_gold.gold_views_account_2  NP
       ON CEG.externalid1 = NP.AccountSrcId
 WHERE NP.source = 'Newspage_PH'
   AND NP.country = 'IT'
   AND CEG.source = 'Cegedim 46 File'
   AND CEG.country = 'IT'
)q where rn = 1;


create or replace temporary view mapping_manual_poscode_initial
as 
select CustomerId
       , CustomerSrcId
       , ReleatedCustomerId
       , RelatedCustomerSrcId
       , RelationshipType
       , HierarchyName
       , IsManualMap
       , IsAutomatedMap
       , IgnoreMap
       , Country
       , Source
       , ETLDate
       , IsDeleted
       , LastModifiedDate
       , SourceFile
       , PartitionCode
       , PartitionCodeRelated
       , DQ
       , DQR
from (
select ROW_NUMBER() OVER (PARTITION BY Customerid ORDER BY Customerid DESC) rn ,* From 
(
select AccountId AS Customerid
       , AccountSrcId AS CustomerSrcId
       , Execmap AS ReleatedCustomerid
       , AccountSrcIdRelated AS RelatedCustomerSrcId
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 0 AS IgnoreMap
       , country
       , source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted
       , null as  LastModifiedDate
       , null as sourcefile
       , partitioncode
       , partitioncodeRelated
        ,null as DQ
       , null as DQR 
FROM mapping_manual
UNION ALL
select AccountId AS Customerid
       , AccountSrcId AS CustomerSrcId
       , Execmap AS ReleatedCustomerid
       , AccountSrcIdRelated AS RelatedCustomerSrcId
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 0 AS IgnoreMap
       , country
       , source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted
       , null as  LastModifiedDate
       , null as sourcefile
       , partitioncode
       , partitioncodeRelated
        ,null as DQ
       , null as DQR  
from POSCODE_mapping
)q
)w where rn = 1;

create or replace temporary view mapping_manual_poscode
as 
select * from mapping_manual_poscode_initial
UNION 
select AccountId AS Customerid
       , AccountSrcId AS CustomerSrcId
       , CurrentAccountId AS ReleatedCustomerid
       , CurrentAccountSrcId AS RelatedCustomerSrcId
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 0 AS IgnoreMap
       , country
       , source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted
       , null as  LastModifiedDate
       , null as sourcefile
       , partitioncode
       , partitioncode
        ,null as DQ
       , null as DQR  
  from $environment.sales_pharma_cockpit_gold.gold_views_account_2
 where source = 'Newspage_PH'
   and country = 'IT'
   and accountId != currentaccountId;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_relatedcustomer AS TGT
USING mapping_manual_poscode AS SRC
  ON TGT.CustomerId = SRC.CustomerId
WHEN MATCHED THEN UPDATE SET 
TGT.CustomerId = SRC.CustomerId
, TGT.CustomerSrcId = SRC.CustomerSrcId
, TGT.RelatedCustomerId = SRC.ReleatedCustomerId
, TGT.RelatedCustomerSrcId = SRC.RelatedCustomerSrcId
, TGT.RelationshipType = SRC.RelationshipType
, TGT.HierarchyName = SRC.HierarchyName
, TGT.IsManualMap = SRC.IsManualMap
, TGT.IsAutomatedMap = SRC.IsAutomatedMap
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
SRC.CustomerId is not null
THEN INSERT
(
TGT.CustomerId
, TGT.CustomerSrcId
, TGT.RelatedCustomerId
, TGT.RelatedCustomerSrcId
, TGT.RelationshipType
, TGT.HierarchyName
, TGT.IsManualMap
, TGT.IsAutomatedMap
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
SRC.CustomerId
, SRC.CustomerSrcId
, SRC.ReleatedCustomerId
, SRC.RelatedCustomerSrcId
, SRC.RelationshipType
, SRC.HierarchyName
, SRC.IsManualMap
, SRC.IsAutomatedMap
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


CREATE OR REPLACE TEMPORARY VIEW product_final_mapping
AS
select  s.ExecProductId AS ProductId
        , s.ExecProductSrcId AS ProductSrcId
        , u.ExecProductId AS RelatedProductId
        , u.ExecProductSrcId  AS RelatedProductSrcId
        , 'Local Product Map'  AS ProductRelationshipType
        , 1 AS IsAutomatedMap
        , 0 AS IsManualMap
        , 0 AS IgnoreMap
        , u.country AS Country
        , s.source AS Source
        , Current_timestamp AS ETLDate
        , 0 AS IsDeleted
        , Current_timestamp AS LastModifiedDate
        , null AS SourceFile
        , s.partitioncode AS partitioncode
        , u.partitioncode AS partitioncodeRelated
        , null AS DQ
        , null AS DQR
    from $environment.sales_pharma_cockpit_gold.gold_views_execproduct  u
         inner join (select * 
                       from $environment.sales_pharma_cockpit_gold.gold_views_execproduct 
                      where country = 'IT' 
                        and source = 'Cegedim 46 File' ) s 
          on s.productrbcode = u.productrbcode
    where u.country = 'IT' and u.source = 'Newspage_PH';

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct AS TGT
USING product_final_mapping AS SRC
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