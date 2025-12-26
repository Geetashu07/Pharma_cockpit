create or replace temporary view staging_multichannelactivityline as    
select   

IsDeleted,
MultiChannelActivityLineSrcId,
MultiChannelActivitySrcId,
--concat("Veeva_",'MX',"_",MultiChannelActivitySrcId) as  MultiChannelActivityId,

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
LastModifiedDate,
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
cast("Veeva_IFCN_NA" as STRING) as Source,
current_timestamp() as ETLDate,
SourceFile

FROM dedup_multichannelactivityline --a left join staging_recordtype b on a.RecordTypeId = b.Id 
--where Country in $countries

