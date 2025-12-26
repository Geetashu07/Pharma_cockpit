create or replace temporary view dedup_cycle AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY (SystemModstamp,source_filename, date_inserted) DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS CycleSrcId,
IsDeleted AS IsDeleted,
Name AS CycleName,
Description_vod__c AS CycleDescription,
Country_Code_QS__c AS Country,
RB_Line_of_Business__c as Channel_LOV,
Status_vod__c AS Status_LOV,
External_Id_vod__c AS ExternalId,
Start_Date_vod__c AS StartDate,
End_Date_vod__c AS EndDate,
Over_Reached_Threshold_vod__c AS OverReachedThreshold,
Under_Reached_Threshold_vod__c AS UnderReachedThreshold,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate
FROM LAND_cycle
) as x

WHERE ROWNUM =1
