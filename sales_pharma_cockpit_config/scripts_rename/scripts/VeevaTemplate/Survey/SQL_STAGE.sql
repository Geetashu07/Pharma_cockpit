create or replace temporary view staging_survey as    
select
concat("$source_",Country,"_",SurveySrcId) as SurveyId
,SurveySrcId
,Country
,concat("$source_",Country,"_",SalesRepSrcId) as SalesRepId
,SalesRepSrcId
,IsDeleted
,SurveyName
,AssignmentType
,Channels
,EndDate
,IsExpired
,ExternalID
,Language
,Lock
,Opened
,ExecProductSrcId
,concat("$source_",Country,"_",ExecProductSrcId) as ExecProductId
,StartDate
,Status
,MaxScore
,MinScore
,AccountTypes
,Autotarget
,EnableEmployeeComment
,ProfilingSurvey
,CalculateCustomScore
,CurrencyIsoCode
,RecordTypeId
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,SystemModstamp
,MayEdit
,IsLocked
,LastViewedDate
,LastReferencedDate
,dateInserted
,cast("$source" as STRING) as Source
,current_timestamp() as ETLDate
    
FROM dedup_survey
where Country in $countries