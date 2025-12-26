create or replace temp view staging_SampleInventory
as
select
d.SampleInventorySrcId,
concat(d.Source, "_", sr.Country, "_", d.SampleInventorySrcId) as SampleInventoryId,
d.SalesRepSrcId,
concat(d.Source, "_", sr.Country, "_", d.SalesRepSrcId) as SalesRepId,
d.IsDeleted,
d.CreatedDate,
d.LastModifiedDate,
d.InventoryName,
d.IsAudit,
d.InventoryDateTime,
d.InventoryFor,
d.InventoryFromDate,
d.InventoryType,
d.MobileCreatedDateTime,
d.MoblieLastModifiedDateTime,
d.PreviousInventoryDateTime,
d.Status_LOV,
d.SubmittedDate,
d.IsSubmitted,
d.Source,
sr.Country,
current_timestamp as ETLDate,
d.SourceFile,
null as DQ,
null as DQR
from dedup_SampleInventory d
left join $environment.salesrep_2 sr on d.SalesRepSrcId = sr.SalesRepSrcId
    and replace(to_date(d.InventoryDateTime),'-','') between sr.startdate and sr.enddate
    and sr.Source = '$source'
where sr.Country in $countries;