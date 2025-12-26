create or replace temporary view staging_cycle  as  
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
concat("Veeva_",Country,"_",CycleSrcId) AS CycleId,
CycleSrcId,
IsDeleted,
CycleName,
CycleDescription,
'O' AS RouteType,
Country,
null as Channel,
Channel_LOV,
Status_LOV,
ExternalId,
StartDate,
EndDate,
cast(OverReachedThreshold as DOUBLE) as OverReachedThreshold,
cast(UnderReachedThreshold as DOUBLE) as UnderReachedThreshold,
'Unknown' as DataQuality,
0 as EditedByApp,
null as DQReason,
CreatedDate,
LastModifiedDate,
cast(null as integer) as DQ,
cast(null as Array<string>) as DQR

FROM dedup_cycle
where Country in $countries
