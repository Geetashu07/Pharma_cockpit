create or replace temporary view staging_cycle  as  
select
current_timestamp() AS ETLDate,
cast("Veeva_IFCN_NA" AS STRING) AS Source,
SourceFile,
CycleSrcId,
Country,
IsDeleted,
OwnerId as SalesRepSrcId,
CycleName,
CycleDescription,
null as Channel,
Channel_LOV,
Status_LOV,
ExternalId,
StartDate,
EndDate,
cast(OverReachedThreshold as DOUBLE) as OverReachedThreshold,
cast(UnderReachedThreshold as DOUBLE) as UnderReachedThreshold,
'Unknown' as DataQuality,
null as DQReason,
CreatedDate,
LastModifiedDate,
cast(null as integer) as DQ,
cast(null as Array<string>) as DQR

FROM dedup_cycle 

