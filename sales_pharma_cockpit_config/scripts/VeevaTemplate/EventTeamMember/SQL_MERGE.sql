create or replace temporary view staging_uniqueuserterritoryhistory
as
select * from 
(
SELECT s.*,concat("Veeva_",e.Country,"_",s.EventTeamMemberSrcId) AS EventTeamMemberId,
concat("Veeva_",e.Country,"_",s.EventSrcId) AS EventId,
concat("Veeva_",e.Country,"_",s.SalesRepSrcId) AS SalesRepId,
e.Country 
from staging_eventteammember as s
join $environment.sales_pharma_cockpit_gold.mart_Event as e on s.EventSrcId=e.EventSrcId and e.Source = 'Veeva' and e.Country in $countries
)
;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_eventteammember as TRG
USING 

staging_uniqueuserterritoryhistory

AS SRC
ON TRG.EventTeamMemberSrcId = SRC.EventTeamMemberSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
 ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
EventTeamMemberId=SRC.EventTeamMemberId,
EventTeamMemberSrcId=SRC.EventTeamMemberSrcId,
EventId=SRC.EventId,
EventSrcId=SRC.EventSrcId,
Role=SRC.Role,
SalesRepId=SRC.SalesRepId,
SalesRepSrcId=SRC.SalesRepSrcId,
IsDeleted=SRC.IsDeleted,
Name=SRC.Name,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Country=SRC.Country,
--UserTerritoryId= SRC.UserTerritoryId,
DQ=NULL,
DQR=NULL


WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
EventTeamMemberId,
EventTeamMemberSrcId,
EventId,
EventSrcId,
Role,
SalesRepId,
SalesRepSrcId,
IsDeleted,
Name,
CreatedDate,
LastModifiedDate,
Country,
--UserTerritoryId,
DQ,
DQR

)
VALUES
    (
	SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.EventTeamMemberId,
SRC.EventTeamMemberSrcId,
SRC.EventId,
SRC.EventSrcId,
SRC.Role,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.IsDeleted,
SRC.Name,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Country,
--SRC.UserTerritoryId,
null,
null
)