create or replace temporary view staging_AssortmentLine as
select
a.AssortmentLineSrcId,
a.IsDeleted,
a.AssortmentLineName,
a.CurrencyCode,
a.RecordTypeId,
a.CreatedDate,
a.CreatedById,
a.LastModifiedDate,
a.LastModifiedById,
a.SystemModstamp,
current_timestamp() AS ETLDate,
a.MayEdit,
a.IsLocked, 
a.AssortmentSrcId,
a.ParentSection,
a.Product,
a.SectionLabel,
a.Sorting,
a.ExternalID,
a.InsertedDate,
a.MonthId,
a.DateId,
a.source,
a.SourceFile
from dedup_AssortmentLine as a
where a.DateId = (select max(dedup_AssortmentLine.DateId) from dedup_AssortmentLine) -- get the most recent assortmentLine
and a.isDeleted = false
and a.AssortmentSrcId is not null


