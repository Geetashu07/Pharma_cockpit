create or replace temporary view staging_uniqueuserterritoryhistory
as
select * from 
(
SELECT  a.*,t1.UserTerritoryId ,
ROW_NUMBER() OVER(PARTITION by a.TOTId, a.SalesRepId ORDER BY t1.UserTerritoryId desc) as rn
from staging_veeva_timeoffterritory as a
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_UserTerritory_2 t1 
    on a.SalesRepId = t1.SalesRepId 
    and a.TimeOffDateKey >= coalesce(t1.startdate,0) 
    and a.TimeOffDateKey <= coalesce(t1.enddate,99999999) 
    and t1.Source = 'Veeva' 
    and t1.Country in $countries
)
where rn=1
;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_veeva_timeoffterritory as TRG
USING 
staging_uniqueuserterritoryhistory
AS SRC
ON TRG.TOTSrcId  = SRC.TOTSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
 TOTId=SRC.TOTId,
TOTSrcId=SRC.TOTSrcId,
IsDeleted=SRC.IsDeleted,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
SalesRepId=SRC.SalesRepId,
SalesRepSrcId=SRC.SalesRepSrcId,
TimeOffDateKey=SRC.TimeOffDateKey,
TimeOffDate=SRC.TimeOffDate,
Status_LOV=SRC.Status_LOV,
TimeOffDesc=SRC.TimeOffDesc,
TimeOffDuration=SRC.TimeOffDuration,
HoursOff = SRC.HoursOff,
ReasonDesc_LOV=SRC.ReasonDesc_LOV,
TerritoryName=SRC.TerritoryName,
Comment=SRC.Comment,
Country=SRC.Country,
SourceFile=SRC.SourceFile,
Source = SRC.Source,
UserTerritoryId = SRC.UserTerritoryId

WHEN NOT MATCHED
THEN INSERT 
    (TOTId,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
SalesRepId,
SalesRepSrcId,
TimeOffDateKey,
TimeOffDate,
Status_LOV,
TimeOffDesc,
TimeOffDuration,
HoursOff,
ReasonDesc_LOV,
TerritoryName,
Comment,
Country,
SourceFile,
Source,
UserTerritoryId
)

VALUES
    (SRC.TOTId,
SRC.TOTSrcId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.TimeOffDateKey,
SRC.TimeOffDate,
SRC.Status_LOV,
SRC.TimeOffDesc,
SRC.TimeOffDuration,
SRC.HoursOff,
SRC.ReasonDesc_LOV,
SRC.TerritoryName,
SRC.Comment,
SRC.Country,
SRC.SourceFile,
SRC.Source,
SRC.UserTerritoryId

)
	
	














