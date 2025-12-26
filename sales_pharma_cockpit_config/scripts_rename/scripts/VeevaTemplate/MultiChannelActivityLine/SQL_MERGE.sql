MERGE INTO $environment.multichannelactivityline as TRG
USING 
(
select 
a.*,
concat("Veeva_",m.Country,"_",a.MultiChannelActivityLineSrcId) as  MultiChannelActivityLineId,
concat("Veeva_",m.Country,"_",a.MultiChannelActivitySrcId) as  MultiChannelActivityId,
r.Name as SRecordType,
m.Country 
from  staging_multichannelactivityline a 
left join  staging_recordtype  r on a.RecordTypeId = r.Id  
left join (Select distinct(MultichannelSrcId),Country,Source from $environment.multichannel) m on a.MultiChannelActivitySrcId = m.MultiChannelSrcId and m.Source = 'Veeva' and m.Country in $countries
) as SRC
ON TRG.MultiChannelActivityLineId = SRC.MultiChannelActivityLineId  and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED  THEN

UPDATE SET

MultiChannelActivityLineId = SRC.MultiChannelActivityLineId,
MultiChannelActivityLineSrcId = SRC.MultiChannelActivityLineSrcId,
IsDeleted = SRC.IsDeleted,
MultiChannelActivitySrcId = SRC.MultiChannelActivitySrcId,
MultiChannelActivityId = SRC.MultiChannelActivityId,
TRG.RecordType  = SRC.SRecordType,
country = SRC.country,
RecordTypeId = SRC.RecordTypeId,
ActivityDateKey = SRC.ActivityDateKey, --20190711
DetailGroupSrcId = SRC.DetailGroupSrcId,
ExecProductSrcId = SRC.ExecProductSrcId,
EventType = SRC.EventType,
EventSubType = SRC.EventSubType,
ViewOrder = SRC.ViewOrder,
KeyMessageSrcId = SRC.KeyMessageSrcId,
PresentationSrcId = SRC.PresentationSrcId,
Duration = SRC.Duration,
Reaction = SRC.Reaction,
CreatedDate=SRC.CreatedDate,
LastModifiedDate = SRC.LastModifiedDate,
PitcherContentId = SRC.PitcherContentId,
PitcherContentName = SRC.PitcherContentName,
PitcherContentCategory = SRC.PitcherContentCategory,
PitcherContentSubCategory = SRC.PitcherContentSubCategory,
PitcherContentTopic = SRC.PitcherContentTopic,
PitcherContentLanguage = SRC.PitcherContentLanguage,
PitcherContentKeyword = SRC.PitcherContentKeyword,
PitcherContentURL = SRC.PitcherContentURL,
PitcherSurveyQuestion = SRC.PitcherSurveyQuestion,
PitcherSurveyAnswer = SRC.PitcherSurveyAnswer,
PitcherContentGroup = SRC.PitcherContentGroup,
Source = SRC.Source,
ETLDate = SRC.ETLDate,
SourceFile =  SRC.SourceFile,
DQ = NULL,
DQR = NULL



WHEN NOT MATCHED
THEN INSERT (

MultiChannelActivityLineId ,
MultiChannelActivityLineSrcId,
IsDeleted ,
MultiChannelActivitySrcId ,
MultiChannelActivityId ,
RecordType  ,
country ,
RecordTypeId  ,
ActivityDateKey  , --20190711
DetailGroupSrcId  ,
ExecProductSrcId  ,
EventType  ,
EventSubType ,
ViewOrder ,
KeyMessageSrcId ,
PresentationSrcId ,
Duration ,
Reaction ,
CreatedDate,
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
Source,
ETLDate,
SourceFile,
DQ,
DQR

)
VALUES
(

SRC.MultiChannelActivityLineId,
SRC.MultiChannelActivityLineSrcId,
SRC.IsDeleted,
SRC.MultiChannelActivitySrcId,
SRC.MultiChannelActivityId,
SRC.RecordType,
SRC.country,
SRC.RecordTypeId,
SRC.ActivityDateKey, --20190711
SRC.DetailGroupSrcId,
SRC.ExecProductSrcId,
SRC.EventType,
SRC.EventSubType,
SRC.ViewOrder,
SRC.KeyMessageSrcId,
SRC.PresentationSrcId,
SRC.Duration,
SRC.Reaction,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.PitcherContentId,
SRC.PitcherContentName,
SRC.PitcherContentCategory,
SRC.PitcherContentSubCategory,
SRC.PitcherContentTopic,
SRC.PitcherContentLanguage,
SRC.PitcherContentKeyword,
SRC.PitcherContentURL,
SRC.PitcherSurveyQuestion,
SRC.PitcherSurveyAnswer,
SRC.PitcherContentGroup,
SRC.Source,
SRC.ETLDate,
SRC.SourceFile,

NULL,NULL
)