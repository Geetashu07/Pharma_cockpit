create or replace temporary view dedup_veeva_timeoffterritory AS
SELECT * FROM (
Select
    row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC,date_inserted DESC) as ROWNUM,
Id AS TOTSrcId,
IsDeleted AS IsDeleted,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
OwnerId AS SalesRepSrcId,
Date_vod__c AS TimeOffDate,
Status_vod__c AS Status_LOV,
Time_vod__c AS TimeOffDesc,
Hours_vod__c AS TimeOffDuration,
Reason_vod__c AS ReasonDesc_LOV,
Territory_vod__c AS TerritoryName,
Comment_QS__c AS Comment,
Country_Code__c AS Country,
Source_Filename AS SourceFile

FROM LAND_veeva_timeoffterritory
where  Hours_vod__c is not null) as x
WHERE ROWNUM = 1