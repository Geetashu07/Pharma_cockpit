create or replace temporary view staging_questionResponse as    
select
concat("$source_",Country,"_",QuestionResponseSrcId) as QuestionResponseId
,QuestionResponseSrcId
,Type
,Country
,Required
,SurveyQuestionSrcId
,concat("$source_",Country,"_",SurveyQuestionSrcId) as SurveyQuestionId
,ExternalId
,MaxScore
,Score
,SurveyTargetSrcId
,concat("$source_",Country,"_",SurveyTargetSrcId) as SurveyTargetId
,MayEdit
,InactiveCondition
,IsDeleted
,IsLocked
,Date
,CurrencyIsoCode
,SystemModstamp
,SurveyResponse
,CreatedById
,RecordTypeId
,CreatedDate
,LastModifiedById
,LastModifiedDate
,AdditionalComment
,cast("$source" as STRING) as Source
,current_timestamp() as ETLDate 
FROM dedup_questionResponse
where Country in $countries