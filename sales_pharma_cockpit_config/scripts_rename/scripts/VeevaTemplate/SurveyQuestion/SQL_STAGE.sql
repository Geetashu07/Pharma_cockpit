create or replace temporary view staging_surveyQuestion as    
select
concat("$source_",Country,"_",SurveyQuestionSrcId) as SurveyQuestionId
,SurveyQuestionSrcId
,country
,concat("$source_",Country,"_",ParentSurveyQuestionSrcId) as ParentSurveyQuestionId
,ParentSurveyQuestionSrcId
,Required
,ResponseChoice
,ExternalID
,QuestionType
,QuestionTypeDesc
,HCPLevel
,CalculationField
,concat("$source_",Country,"_",SurveySrcId) as SurveyId
,SurveySrcId
,MayEdit
,MaxScore
,MinScore
,SurveyQuestion
,`QuestionOrder`
,IsCoachingObjectiveQuestion
,IsLocked
,CurrencyIsoCode
,SystemModstamp
,CreatedById
,RecordTypeId
,IsDeleted
,CreatedDate
,SourceID
,Question
,LastModifiedDate
,LastModifiedById
,cast("$source" as STRING) as Source
,current_timestamp() as ETLDate 
FROM dedup_surveyQuestion
where Country in $countries