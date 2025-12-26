create or replace temp view staging_SampleLot
as
select
d.SampleLotSrcId,
concat(d.Source, "_", sr.Country, "_", d.SampleLotSrcId) as SampleLotId,
d.SalesRepSrcID,
concat(d.Source, "_", sr.Country, "_", d.SalesRepSrcID) as SalesRepId,
d.IsDeleted,
d.IsActive,
d.CalculatedQuantity,
d.ExpirationDate,
d.ExecProductSrcID,
concat(d.Source, "_", sr.Country, "_", d.ExecProductSrcID) as ExecProductID,
d.SampleName,
d.SampleLotName,
d.UnitOfMeasurement,
d.CreatedDate,
d.LastModifiedDate,
d.Source,
sr.Country,
d.ETLDate,
d.SourceFile,
nulL as DQ,
null as DQR
from dudup_SampleLot d
left join $environment.sales_pharma_cockpit_gold.mart_salesrep_2 sr on d.SalesRepSrcID = sr.salesrepsrcid
    and replace(to_date(d.lastmodifieddate),'-','') between sr.startdate and sr.enddate
where sr.Country in $countries
and sr.Source = '$source';