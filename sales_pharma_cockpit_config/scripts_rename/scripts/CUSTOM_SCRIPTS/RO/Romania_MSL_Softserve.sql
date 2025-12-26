Insert into mart.execrelatedproduct

select  u.ExecProductId, 
        u.ExecProductSrcId,
        s.ExecProductId, 
        s.ExecProductSrcId,
        'Local Product Map' 
        , 1 
        , 0
        , 0
        , u.country
        , u.source
        , Current_timestamp
        , 0
        , Current_timestamp
        , null
        , u.partitioncode
        , s.partitioncode
        , NULL
        , NULL   
  from gold_views.execproduct  u
       inner join (select * 
                     from gold_views.execproduct 
                    where country = 'RO' 
                      and source = 'Universal' 
                      ) s 
                          on s.productrbcode = u.productrbcode
where u.country = 'RO' 
  and u.source = 'Softserve' 
  and u.externalid5 <> 1
 and  SHA1(CONCAT_WS('_', u.ExecProductId, s.ExecProductId)) not in (select SHA1(CONCAT_WS('_', ProductId ,RelatedProductId))  from mart.execrelatedproduct );

Insert into mart.relatedcustomer

select Accountidn as Customerid
       , AccountSrcId as CustomerSrcId
       , AccountIdo as ReleatedCustomerid
       , AccountSrcIdRelated
       , 'Pharmacy Legal Entity' as RelationshipType
       , NULL AS HierarchyName
       , 0 as isManualMap
       , 1 as   IsAutomatedMap
       , 'false' AS IgnoreMap
       , Country
       , source
       , current_timestamp as ETLDATE
       , 0 as IsDeleted  
       , null as  LastModifiedDate
       , null as sourcefile
       , PartitionCode
       , PartitionCodeRelated
       , null as DQ
       , null as DQR  
  from (
 
 select a.AccountId as AccountIDo
        , a.AccountSrcId AS AccountSrcIdRelated
        , x.AccountId as Accountidn
        , x.AccountSrcId
        , x.source
        , x.Country
        , a.PartitionCode 
        , x.PartitionCode AS PartitionCodeRelated
   from gold.account_2 a
        inner join ( select AccountId
                            , AccountSrcId
                            , ExternalId1
                            , source
                            , Country 
                            , PartitionCode
                       from gold.account_2 
                      where country = 'RO' 
                        and source in ('Softserve') 
                        and islatest is true) x 
                on x.Externalid1 = a.AccountSrcId 
             where a.country = 'RO' 
               and a.source in ('Universal') 
               and a.islatest is true) q
  where Concat(Accountidn, AccountIdo) 
 not in ( select concat(Customerid,RelatedCustomerId) 
            from mart.relatedcustomer 
           where country = 'RO');

insert into mart.relatedrep

select x.salesrepid as SalesRepId, 
       x.salesrepSrcId,
       s.SalesRepId as RelatedSalesRepId ,
       s.salesrepsrcid as RelatedSalesrepSrcId,
       'RO' as  Country ,
       'Softserve' as Source ,
       'Softserve to Alloga' as RelationshipType ,
       0 as  IsManualMap ,
       1 as IsAutomatedMap ,
       0 as  Active ,
       0 as  Isdeleted ,
       x.partitioncode,
       s.partitioncode,
       null as  DQ ,
       null as DQR 
  from gold.salesrep_2 s
inner join (select ExternalId
                   , SalesRepId
                   , salesrepSrcId
                   , country
                   , source  
                   , partitioncode
              from gold.salesrep_2 
             where country = 'RO' 
               and source = 'Softserve') x 
        on x.externalid = s.ExternalId
where s.country = 'RO' 
  and s.source = 'Universal' 
  and concat(x.salesrepid,s.salesrepid) not in (select concat(Salesrepid,relatedsalesrepid)  
                                                  from mart.relatedrep);
create or replace temporary view x 
as
select 
call.CallId -- rp.ProductId,
,pgp.ProductId --, InStock
, '1' as ismsl
, pg.ProductGroupId
from mart.call
inner join mart.productgroup pg on CallDateKey between startdate and enddate and pg.Country = 'RO' and pg.source = 'Softserve'
inner join mart.productgroupproduct pgp on pg.ProductGroupId = pgp.ProductGroupId and pgp.Country = 'RO'
where call.country = 'RO' and call.source = 'Universal' and callStatus = 'Completed'

UNION ALL

select CallId
       , ExecProductId AS ProductId
       , '0' as ismsl
       , null as ProductGroupId 
  from mart.distributionaudit 
 where country = 'RO' 
   and source = 'Universal'
   and execproductid not in (select productid from mart.productgroupproduct where country = 'RO');



create or replace temporary view y 

as
select CallId, 
rp.ProductId, '0' as ismsl
, '' as ProductGroupId
 from mart.distributionaudit da
inner join mart.execproduct p on p.ExecProductId = da.ExecProductId and externalid5 <> '1'
inner join mart.execrelatedproduct rp on  da.ExecProductId = rp.RelatedProductId
where da.country = 'RO' and concat(CallId, rp.productid) not in (select concat(callid,productid) from x);


create or replace temporary view  a 
as
select * from
(Select * from x 
union 
select * from y) 
group by Callid , Productid, ismsl, ProductGroupId;

create or replace temporary view dedup_msl
as
select * from (
select  'RO'as Country
       , 'Softserve' as source 
	     , ProductGroupId
	     , 'Visible' as Type
	     , 'Visit' as Period
	     , activityDateKey as activityDateKey
       , productid
       , ismsl 
       , RelatedCustomerId
       , RelatedSalesRepId 
       , SalesTerritoryId 
       , instock 
       , round(Sum(facingssimple),0) as facings 
       , Picturetaken 
       , current_timestamp as Updateddate
       , 0
       , NULL 
       , row_number() over (partition by ProductGroupId, productid, ismsl, activityDateKey, RelatedCustomerId, RelatedSalesRepId, SalesTerritoryId, instock, Picturetaken order by productgroupid) as rn --deduplicating because of many softserve id's leading to same hermes id

from (


select da.Country
       , da.source
	   , ProductGroupId
	   , a.callid
    , rp.relatedproductid as productid
	   , a.ismsl
	   , da.execaccountid 
	   , rc.RelatedCustomerId
	   , da.activityDateKey
	   , rr.RelatedSalesRepId
	   , at.SalesTerritoryId
       , case when instock is null then 0 else instock end as instock 
       , case when PictureTaken is null then 0 else PictureTaken end as PictureTaken
       , case when cast(FacingsSimple as decimal) is null then 0 else cast(FacingsSimple as decimal) end as FacingsSimple

from a 
              inner join mart.execrelatedproduct rp 
                         on a.productid = rp.ProductId 
                         and rp.country = 'RO' 
                         and rp.source = 'Softserve'

              inner join mart.distributionaudit da --mart.distributionaudit da
                         on a.callid = da.callid
                         and da.execproductid = rp.relatedproductid
                         
              inner join mart.relatedrep rr
                         on da.salesrepid = rr.relatedsalesrepid
                                        
              inner join mart.relatedcustomer rc
                         on da.execaccountid = rc.relatedcustomerid
                         
              inner join gold.accountterritory_2 at
                         on rc.relatedcustomerid = at.execaccountid
                         and at.IsLatest = 1 and at.iscurrent = 1
                         
                         )q
        group by ProductGroupId, 
                 productid, 
		             ismsl, 
		             activityDateKey, 
		             RelatedCustomerId, 
		             RelatedSalesRepId, 
		             SalesTerritoryId, 
		             instock, 
		             Picturetaken
       )qe 
      where rn = 1;

create or replace temporary view msl_final
as 
select Country
       , source 
	   , ProductGroupId
	   , Type
	   , Period
	   , activityDateKey
       , productid
       , ismsl 
       , RelatedCustomerId
       , RelatedSalesRepId 
       , SalesTerritoryId 
       , instock 
       , facings
       , Picturetaken 
       , current_timestamp as Updateddate
       , 0
       , NULL 
       FROM dedup_msl;

delete from mart.distribution  where source = 'Softserve' and Country = 'RO';

insert into mart.distribution 

select * from msl_final;