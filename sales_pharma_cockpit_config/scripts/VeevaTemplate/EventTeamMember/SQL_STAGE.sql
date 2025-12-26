create or replace temporary view staging_eventteammember  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
EventTeamMemberSrcId,
EventSrcId,
Role,
SalesRepSrcId,
IsDeleted,
Name,
CreatedDate,
LastModifiedDate

FROM dedup_eventteammember


