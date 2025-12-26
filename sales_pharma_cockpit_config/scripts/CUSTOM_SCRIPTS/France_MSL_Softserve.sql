Insert into $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct

select  s.ExecProductId, s.ExecProductSrcId, u.ExecProductId, u.ExecProductSrcId, 'Local Product Map' , 1 ,0, 0, u.country, s.source, Current_timestamp, 0,Current_timestamp, null, u.Partitioncode , s.Partitioncode, null, null   from $environment.sales_pharma_cockpit_gold.gold_views_execproduct  u
inner join (select * from $environment.sales_pharma_cockpit_gold.gold_views_execproduct where country = 'FR' and source = 'Softserve' and externalid5 <> 1) s on s.externalid1 = u.EANCode
where u.country = 'FR' and u.source = 'Universal' 
and  SHA1(CONCAT_WS('_', u.ExecProductId, s.ExecProductId)) not in (select SHA1(CONCAT_WS('_', ProductId ,RelatedProductId))  from $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct );


Insert into $environment.sales_pharma_cockpit_gold.mart_relatedcustomer

select Accountidn as Customerid, accountsrcid, AccountIdo as ReleatedCustomerid, accountsrcidrelated, 'Pharmacy Legal Entity' as RelationshipType, NULL AS HierarchyName, 0 as isManualMap, 1 as   IsAutomatedMap, 0 AS IgnoreMap, Country, source, current_timestamp as ETLDATE, 0 as IsDeleted  , null as  LastModifiedDate, null as sourcefile, partitioncode, partitioncoderelated, null as DQ, null as DQR  from (
select a.AccountId as AccountIDo, x.accountsrcid, x.AccountId as Accountidn, a.accountsrcid as accountsrcidrelated, x.source, x.Country, x.partitioncode, a.partitioncode as partitioncoderelated from $environment.sales_pharma_cockpit_gold.gold_views_account_2 a
inner join (  select AccountId, accountsrcid, ExternalId1, source, Country, partitioncode from $environment.sales_pharma_cockpit_gold.gold_views_account_2 where country = 'FR' and source in ('Softserve')) x on x.Externalid1 = a.AccountSrcId 
where a.country = 'FR' and a.source in ('Universal'))q
where Concat(Accountidn, AccountIdo) not in (select concat(Customerid,RelatedCustomerId) from $environment.sales_pharma_cockpit_gold.mart_relatedcustomer where country = 'FR');

insert into $environment.sales_pharma_cockpit_gold.mart_relatedrep

select 
  x.salesrepid as SalesRepId, 
  x.salesrepsrcid,
  s.SalesRepId as RelatedSalesRepId ,
  s.salesrepsrcid as RelatedSalesRepId,
  'FR' as  Country ,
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
  from $environment.sales_pharma_cockpit_gold.gold_views_salesrep_2 s
inner join (select ExternalId, SalesRepId, country, source, partitioncode, salesrepsrcid  from $environment.sales_pharma_cockpit_gold.gold_views_salesrep_2 where country = 'FR' and source = 'Softserve')x on x.externalid = s.SalesRepSrcId
where s.country = 'FR' and s.source = 'Universal' and concat(x.salesrepid,s.salesrepid) not in (select concat(Salesrepid,relatedsalesrepid)  from $environment.sales_pharma_cockpit_gold.mart_relatedrep);


create or replace temporary view x 
as


select 
call.CallId -- rp.ProductId,
,pgp.ProductId --, InStock
, '1' as ismsl
, pg.ProductGroupId
from $environment.sales_pharma_cockpit_gold.mart_call call
inner join $environment.sales_pharma_cockpit_gold.mart_productgroup pg on CallDateKey between startdate and enddate and pg.Country = 'FR' and pg.source = 'Softserve'
inner join $environment.sales_pharma_cockpit_gold.mart_productgroupproduct pgp on pg.ProductGroupId = pgp.ProductGroupId and pgp.Country = 'FR'
where call.country = 'FR' and call.source = 'Softserve' and callStatus = 'Completed';


create or replace temporary view y 

as

select CallId, 
rp.ProductId, '0' as ismsl
, '' as ProductGroupId
 from $environment.sales_pharma_cockpit_gold.mart_distributionaudit da
inner join $environment.sales_pharma_cockpit_gold.mart_execproduct p on p.ExecProductId = da.ExecProductId and externalid5 <> '1'
inner join $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct rp on  da.ExecProductId = rp.RelatedProductId
where da.country = 'FR' and concat(CallId, rp.productid) not in (select concat(callid,productid) from x);


create or replace temporary view  a 
as
select * from
(Select * from x 
union 
select * from y) 
group by Callid , Productid, ismsl, ProductGroupId;



create or replace temporary view MSL
as
Select 'FR'as Country, 'Softserve' as source ,ProductGroupId, 'Visible' as Type, 'Visit' as Period, activityDateKey as activityDateKey, 
productid,
ismsl, RelatedCustomerId, /*CustomerId,*/ RelatedSalesRepId, SalesTerritoryId, instock, round(Sum(facingssimple),0) as facings, Picturetaken, current_timestamp as Updateddate, 0, NULL 
From ( 
select da.Country,da.source,ProductGroupId,a.callid,a.productid,a.ismsl, q.execaccountid, rc.RelatedCustomerId , q.activityDateKey,rm.RelatedSalesRepId,  at2.SalesTerritoryId
, case when instock is null then 0 else instock end as instock 
, case when PictureTaken is null then 0 else PictureTaken end as PictureTaken,
case when FacingsSimple is null then 0 else FacingsSimple end as FacingsSimple
from a 
inner join $environment.sales_pharma_cockpit_gold.mart_execrelatedproduct rp on a.productid = rp.ProductId and rp.country = 'FR' and rp.source = 'Softserve'
inner join trinity_dev_domain_sales.sales_pharma_cockpit_gold.q q on a.callid = q.callid
left join $environment.sales_pharma_cockpit_gold.mart_relatedrep rm on  q.SalesRepId = rm.SalesRepId 
  left join $environment.sales_pharma_cockpit_gold.mart_relatedcustomer rc on rc.CustomerId = q.execaccountid 
  left join $environment.sales_pharma_cockpit_gold.gold_accountterritory_2 at2 on at2.ExecAccountId = rc.CustomerId and IsLatest = 1 and iscurrent = 1
left outer join $environment.sales_pharma_cockpit_gold.mart_distributionaudit da on rp.RelatedProductId = da.ExecProductId and da.CallId = a.CallId)m 

group by ProductGroupId, productid, ismsl, activityDateKey, RelatedCustomerId, RelatedSalesRepId, SalesTerritoryId, instock, Picturetaken;


delete from $environment.sales_pharma_cockpit_gold.mart_distribution  where source = 'Softserve' and Country = 'FR';

insert into $environment.sales_pharma_cockpit_gold.mart_distribution 

select * from MSL;