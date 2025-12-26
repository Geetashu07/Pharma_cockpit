create or replace temporary view staging_veeva_timeoffterritory as    
select
concat('Veeva_',Country,'_',TOTSrcId) AS TOTId,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
concat('Veeva_',Country,'_',SalesRepSrcId) AS SalesRepId,
SalesRepSrcId,
date_format(cast(TimeOffDate as TIMESTAMP), 'yyyy-MM-dd') AS TimeOffDate,
cast(date_format(cast(TimeOffDate as TIMESTAMP), 'yyyyMMdd') as Integer) AS TimeOffDateKey,
Status_LOV,
TimeOffDesc,
-- hardcoded 8, 1 when TimeOffDuration > 1 - task 12369 Hours_vod__c = > Hours_off_vod__c in column TimeOffDuration 
case when (cast(TimeOffDuration as double) / 8 ) > 1 then (cast(TimeOffDuration as double) / 8 ) 
     when (cast(TimeOffDuration as double) / 8 ) < 0 then (cast(TimeOffDuration as double) / 8 )
else cast(TimeOffDuration as double) / 8 
end as TimeOffDuration,
cast(TimeOffDuration as int) as HoursOff,

ReasonDesc_LOV,
TerritoryName,
Comment,
Country,
SourceFile,
cast("Veeva" as string) as Source

FROM dedup_veeva_timeoffterritory
where Country in $countries