create or replace temporary view staging_surveyTarget as    
select
concat("$source_",Country,"_",SurveyTargetSrcId) as SurveyTargetId
,SurveyTargetSrcId
,Country
,AccountSrcId
,concat("$source_",Country,"_",AccountSrcId) as AccountId
,EmployeeSrcId
,concat("$source_",Country,"_",EmployeeSrcId) as EmployeeId
,SalesRepSrcId
,concat("$source_",Country,"_",SalesRepSrcId) as SalesRepId
,SurveySrcId
,concat("$source_",Country,"_",SurveySrcId) as SurveyId
,CoachSrcId
,concat("$source_",Country,"_",CoachSrcId) as CoachId
,UserSrcId
,concat("$source_",Country,"_",UserSrcId) as UserId
,StartDate
,CreatedDate
,EndDate
,Score
,SurveyName
,ManagerComment
,NotCompleted
,CurrencyIsoCode
,Language
,Status
,ReviewDate2
,ReviewDate3
,RecalledDatetime
,SentToEmployeeDatetime
,CompletedDatetime
,SubmittedDateTime
,IsLocked
,LastCoachingId
,1stColorEnergy
,2ndColorEnergy
,IsDeleted
,ExternalID
,SystemModstamp
,LastReferencedDate
,LastModifiedById
,LastModifiedDate
,CreatedById
,LastViewedDate
,cast("$source" as STRING) as Source
,current_timestamp() as ETLDate 
FROM dedup_surveyTarget
where Country in $countries