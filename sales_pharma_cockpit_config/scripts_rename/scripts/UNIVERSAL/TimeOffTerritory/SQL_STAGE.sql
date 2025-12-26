create or replace temporary view staging_veeva_timeoffterritory as    
select
concat('Universal_',Country,'_',TOTSrcId) AS TOTId,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
concat('Universal_',Country,'_',SalesRepSrcId) AS SalesRepId,
SalesRepSrcId,
date_format(cast(TimeOffDate as TIMESTAMP), 'yyyy-MM-dd') AS TimeOffDate,
cast(date_format(cast(TimeOffDate as TIMESTAMP), 'yyyyMMdd') as Integer) AS TimeOffDateKey,
--Status,
TimeOffDesc,
cast(TimeOffDuration as double) AS TimeOffDuration,
ReasonDesc_LOV,
--TerritoryName,
Comment,
Country,
Source_Filename,
cast("Universal" as string) as Source

FROM dedup_veeva_timeoffterritory