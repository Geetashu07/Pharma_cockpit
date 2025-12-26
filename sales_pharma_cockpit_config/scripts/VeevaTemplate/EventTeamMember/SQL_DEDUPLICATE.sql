create or replace temporary view dedup_eventteammember AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS EventTeamMemberSrcId,
Event_vod__c AS EventSrcId,
Role_vod__c AS Role,
Team_Member_vod__c AS SalesRepSrcId,
IsDeleted AS IsDeleted,
Name AS Name,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate

FROM LAND_eventteammember
) as x

WHERE ROWNUM =1