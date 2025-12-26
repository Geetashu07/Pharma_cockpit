--Belgium Customer
--deduplicate cegedim's data
create or replace temporary view first_deduplicate_knitting_ceg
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

select row_numbeR() over (partition by accountid, externalid3 order by accountid, externalid3) rn, *   from gold_views.account_2
where source = 'Cegedim 46 File'
and country = 'GR'
)q;

--filter newspage data
create or replace temporary view newspage_all
as
SELECT * FROM gold_views.account_2
where country = 'GR' 
and source = 'Newspage_PH'
and IsCurrent = 1;

create or replace temporary view newspage_duplicated_rows_externalid1
as
select distinct externalid1
  From (
        SELECT 
        ROW_NUMBER() OVER (PARTITION BY ExternalId1 ORDER BY ExternalId1) rn 
        , * 
        FROM gold_views.account_2
        where country = 'GR' 
        and source = 'Newspage_PH'
        and IsCurrent = 1
        )
where rn = 2 
  and externalid1 is not null;

--1st step
create OR REPLACE temporary view first_knitting
as
select ceg.AccountId AS Customerid
       , ceg.AccountSrcId AS CustomerSrcId
       , nwspg.AccountId AS ReleatedCustomerid
       , nwspg.AccountSrcId AS RelatedCustomerSrcId
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 0 AS IgnoreMap
       , ceg.country
       , ceg.source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted
       , null as  LastModifiedDate
       , null as sourcefile
       , ceg.partitioncode, nwspg.partitioncode AS partitioncodeRelated
       , nwspg.STATUS_LOV
        ,null as DQ
       , null as DQR  
from first_deduplicate_knitting_ceg ceg
     LEFT join (SELECT * 
        FROM newspage_all
       WHERE ExternalId1 NOT IN (SELECT ExternalId1
                                    FROM newspage_duplicated_rows_externalid1)
      ) nwspg
     on ceg.ExternalId3 = CAST(nwspg.ExternalId1 as INT)
     or ceg.ExternalId1 = nwspg.ExternalId3;
     

--2nd step
create OR REPLACE temporary view second_knitting
as
select ceg.AccountId AS Customerid
       , ceg.AccountSrcId AS CustomerSrcId
       , nwspg.AccountId AS ReleatedCustomerid
       , nwspg.AccountSrcId AS RelatedCustomerSrcId
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 0 AS IgnoreMap
       , ceg.country
       , ceg.source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted
       , null as  LastModifiedDate
       , null as sourcefile
       , ceg.partitioncode, nwspg.partitioncode AS partitioncodeRelated
       , nwspg.STATUS_LOV
        ,null as DQ
       , null as DQR  
from ( SELECT * 
         FROM first_deduplicate_knitting_ceg 
        WHERE AccountID NOT IN (select customerid 
                              FROM first_knitting
                            WHERE releatedcustomerid IS NOT NULL)
     ) CEG
       LEFT join newspage_all nwspg
       on ceg.ExternalId1 = nwspg.AccountSrcID
       or ceg.ExternalId2 = nwspg.AccountSrcID;
       

CREATE OR REPLACE TEMPORARY VIEW final_merge
AS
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
select ROW_NUMBER() OVER (PARTITION BY Customerid ORDER BY STATUS_LOV DESC) rn ,* From 
(
select * from first_knitting where releatedcustomerid is not null
UNION 
select * from second_knitting where releatedcustomerid is not null
UNION 
select AccountId AS Customerid
       , AccountSrcId AS CustomerSrcId
       , CurrentAccountId AS ReleatedCustomerId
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
       , partitioncode AS PartitionCode
       , partitioncode AS PartitionCodeRelated
        ,null as DQ
       , null as DQR  
       , NULL AS STATUS_LOV
  from gold_views.account_2
 where source = 'Newspage_PH'
   and country = 'GR'
   and accountId != currentaccountId
)q 
)w where rn = 1;

MERGE INTO mart.relatedcustomer AS TGT
USING final_merge AS SRC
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

--greece product
create OR REPLACE temporary view first_knitting_product
as
select a.ExecProductId AS ProductId
        , a.ExecProductSrcId AS ProductSrcId
        , b.ExecProductId AS RelatedProductId
        , b.ExecProductSrcId AS RelatedProductSrcId
        , 'Local Product Map' AS ProductRelationshipType
        , 1 AS IsAutomatedMap
        , 0 AS IsManualMap
        , 0 AS IgnoreMap
        , b.country
        , a.source
        , Current_timestamp AS ETLDate
        , 0 AS IsDeleted
        ,Current_timestamp AS LastModifiedDate
        , null AS SourceFile
        , a.partitioncode AS partitioncode
        , b.partitioncode AS partitioncodeRelated
        , null AS DQ
        , null AS DQR
 from gold_views.execproduct a 
      inner join gold_views.execproduct b
                 on  a.productrbcode = b.ProductRBCode
  and b.country = 'GR'
  and b.source = 'Newspage_PH'  
where a.country = 'GR' 
  and a.source = 'Cegedim 46 File';

create OR REPLACE temporary view second_knitting_product
as
select ProductId, ProductSrcId, RelatedProductId, RelatedProductSrcId, ProductRelationshipType, IsManualMap, IsManualMap, IgnoreMap, country, source, ETLDate, IsDeleted, LastModifiedDate, SourceFile, partitioncode, partitioncodeRelated, DQ, DQR from (
select a.ExecProductId AS ProductId
        , a.ExecProductSrcId AS ProductSrcId
        , b.ExecProductId AS RelatedProductId
        , b.ExecProductSrcId AS RelatedProductSrcId
        , 'Local Product Map' AS ProductRelationshipType
        , 1 AS IsAutomatedMap
        , 0 AS IsManualMap
        , 0 AS IgnoreMap
        , b.country
        , a.source
        , Current_timestamp AS ETLDate
        , 0 AS IsDeleted
        ,Current_timestamp AS LastModifiedDate
        , null AS SourceFile
        , a.partitioncode AS partitioncode
        , b.partitioncode AS partitioncodeRelated
        , null AS DQ
        , null AS DQR
        , row_number() over (partition by a.ExecProductId order by a.ExecProductId) rn 
 from gold_views.execproduct a
      inner join gold_views.execproduct b
                 on  a.productdisplayname = b.SubBrand_LOV
  and b.country = 'GR'
  and b.source = 'Newspage_PH'  
where a.country = 'GR'
  and a.source = 'Cegedim 46 File'
)q 
where rn = 1;

create OR REPLACE temporary view product_final_knitting
as
select * from first_knitting_product
UNION
select * from second_knitting_product where productid not in (select productid from first_knitting_product);

MERGE INTO mart.execrelatedproduct AS TGT
USING product_final_knitting AS SRC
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