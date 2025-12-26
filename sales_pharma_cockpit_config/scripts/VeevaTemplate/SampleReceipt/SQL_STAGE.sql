create or replace temp view staging_SampleReceipt
as
select
d.SampleReceiptSrcId,
concat(d.Source, "_", s.Country, "_", d.SampleReceiptSrcId) as SampleReceiptId,
d.IsDeleted,
d.CreatedDate,
d.LastModifiedDate,
d.SampleTransactionComments,
d.ConfirmedQuantity,
d.Quantity,
d.SampleLotSrcId,
concat(d.Source, "_", s.Country, "_", d.SampleLotSrcId) as SampleLotId,
d.ReceiptComments,
d.IsReceived,
d.SampleTransactionSrcId,
concat(d.Source, "_", s.Country, "_", d.SampleTransactionSrcId) as SampleTransactionId,
d.TransferredDate,
d.TransferredFromName,
d.TransferredFrom,
d.UnitofMeasurement,
d.Source,
s.Country,
current_timestamp as ETLDate,
d.SourceFile,
null as DQ,
null as DQR
from dedup_SampleReceipt d
left join $environment.sales_pharma_cockpit_gold.mart_SampleLot s on d.SampleLotSrcId = s.SampleLotSrcId and s.country in $countries
where s.Country in $countries
and s.Source = '$source';