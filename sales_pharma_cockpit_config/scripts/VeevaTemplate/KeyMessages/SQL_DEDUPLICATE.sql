create or replace temporary view dedup_keymessages AS
SELECT * FROM (
SELECT
    row_number() OVER (PARTITION BY (Id) ORDER BY (SystemModstamp, Source_Filename, date_inserted) DESC) as ROWNUM,
    Id AS KeyMessagesSrcId,
    IsDeleted AS IsDeleted,
    Account_vod__c AS ExecAccountSrcId,
    Call2_vod__c AS CallSrcId,
    Detail_Group_vod__c AS ExecProductGroupSrcId,
    Product_vod__c AS ExecProductSrcId,
    Presentation_ID_vod__c AS PresentationSrcId,
    Key_Message_vod__c AS KeyMessageSrcId,
    Call_Date_vod__c AS CallDate,
    CreatedDate AS CreatedDate,
    LastModifiedDate AS LastModifiedDate,
    coalesce(Reaction_vod__c,'No reaction') AS Reaction_LOV,
    Segment_vod__c AS Segment,
    Start_Time_vod__c AS StartTime,
    Attendee_Type_vod__c AS AttendeeType,
    Display_Order_vod__c AS DisplayOrder,
    Duration_vod__c AS Duration,
    Source_Filename AS SourceFile,
    SystemModstamp AS SystemModstamp,
	cast(null as string) as Reaction

FROM LAND_keymessages
) as x
WHERE ROWNUM =1
