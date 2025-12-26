create or replace temporary view dedup_veeva_timeoffterritory AS
select * from (
Select
row_number() OVER (PARTITION BY (TOTSrcId, Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
SalesRepSrcId,
TimeOffDate,
NULL AS CyceSrcId,
TimeOffDesc,
TimeOffDuration,
ReasonDesc as ReasonDesc_LOV,
SalesTerritorySrcId,
Comment,
Country,
Source_Filename

FROM LAND_TimeOfTerritory 
)q where rowNum = 1