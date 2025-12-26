create or replace temporary view staging_SentMessage
as
select
'$source' as Source,
b.Country as Country,
concat("$source","_",b.Country,"_",SentMessageSrcId) as SentMessageId,
a.SentMessageSrcId,
concat("$source","_",b.Country,"_",a.SalesRepSrcId) as SalesRepId,
a.SalesRepSrcId,
a.IsDeleted,
r.name as RecordType_LOV,
a.CreatedDate,
a.LastModifiedDate,
concat("$source","_",b.Country,"_",ExecAccountSrcId) as ExecAccountId,
a.ExecAccountSrcId,
a.CaptureDate,
concat("$source","_",b.Country,"_",ContentTypeSrcId) as ContentTypeId,
a.ContentTypeSrcId,
concat("$source","_",b.Country,"_",MultiChannelContentSrcId) as MultiChannelContentId,
a.MultiChannelContentSrcId ,
a.DeliveredDate,
a.LastOpenDate,
a.OpenFlag,
concat("$source","_",b.Country,"_",ExecProductSrcId) as ExecProductId,
a.ExecProductSrcId,
a.SentDate,
a.Status,
concat("$source","_",b.Country,"_",ApprovedDocumentSrcId) as ApprovedDocumentId,
a.ApprovedDocumentSrcId,
a.TotalDuration,
a.TotalClickThrough,
a.PitcherMessage,
a.PitcherStatus,
a.PitcherMessageId,
a.SourceFile,
current_timestamp() as ETLDate

from dedup_SentMessage a
left join staging_recordtype r on a.RecordTypeId = r.Id
left join (select distinct Source, Country, SalesRepSrcId from $environment.SalesRep_2) b
	on a.SalesRepSrcId = b.SalesRepSrcId
where b.country in $countries and b.source = '$source'