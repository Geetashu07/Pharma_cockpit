create or replace temporary view staging_multichannelactivityline as    
select   

IsDeleted,
MultiChannelActivitySrcId,
MultiChannelActivityLineSrcId,
--concat("Veeva_",'MX',"_",MultiChannelActivitySrcId) as  MultiChannelActivityId,
--concat("Veeva_","_",MultiChannelActivityLineSrcId) as  MultiChannelActivityLineId,
--concat("Veeva_","_",MultiChannelActivitySrcId) as  MultiChannelActivityId,
--b.SobjectType as RecordType,
null as RecordType,
RecordTypeId,
ActivityDateKey, --20190711
DetailGroupSrcId,
ExecProductSrcId,
EventType,
EventSubType,
ViewOrder,
KeyMessageSrcId,
PresentationSrcId,
Duration,
Reaction,
CreatedDate,
LastModifiedDate,
SourceFile,
LastModifiedDate LastModifiedDate_2,
PitcherContentId,
PitcherContentName,
PitcherContentCategory,
PitcherContentSubCategory,
PitcherContentTopic,
PitcherContentLanguage,
PitcherContentKeyword,
PitcherContentURL,
PitcherSurveyQuestion,
PitcherSurveyAnswer,
PitcherContentGroup,
cast("Veeva" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile SourceFile_2

FROM dedup_multichannelactivityline --a left join staging_recordtype b on a.RecordTypeId = b.Id 
--where Country in $countries

