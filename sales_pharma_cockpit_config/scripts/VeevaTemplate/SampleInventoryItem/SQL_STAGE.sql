create or replace temp view staging_SampleInventoryItem
as
select
d.SampleInventoryItemSrcId,
concat(d.Source, "_", si.Country, "_", d.SampleInventoryItemSrcId) as SampleInventoryItemId,
d.IsDeleted,
d.CreatedDate,
d.LastModifiedDate,
d.Count,
d.Difference,
d.ExpectedQuantity,
d.ExpirationDate,
d.SampleInventorySrcId,
concat(d.Source, "_", si.Country, "_", d.SampleInventorySrcId) as SampleInventoryId,
-- d.SampleLotSrcId,
-- concat(d.Source, "_", si.Country, "_", d.SampleLotSrcId) as SampleLotId,
-- d.ReasonForDifference,
d.UnitofMeasurement,
d.Source,
si.Country,
current_timestamp as ETLDate,
d.SourceFile,
null as DQ,
null as DQR
from dedup_SampleInventoryItem d
left join $environment.sales_pharma_cockpit_gold.mart_SampleInventory si on d.SampleInventorySrcId = si.SampleInventorySrcId
where si.Country in $countries and si.Source = '$source';