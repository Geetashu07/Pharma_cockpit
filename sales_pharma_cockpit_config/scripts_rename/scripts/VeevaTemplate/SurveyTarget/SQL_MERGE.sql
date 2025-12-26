MERGE INTO $environment.surveyTarget as TRG
USING 
staging_surveyTarget
as SRC
ON TRG.SurveyTargetSrcId = SRC.SurveyTargetSrcId and TRG.Source='$source' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
   SurveyTargetId = SRC.SurveyTargetId
	,SurveyTargetSrcId = SRC.SurveyTargetSrcId
	,Country = SRC.Country
	,AccountSrcId = SRC.AccountSrcId
	,AccountId = SRC.AccountId
	,EmployeeSrcId = SRC.EmployeeSrcId
	,EmployeeId = SRC.EmployeeId
	,SalesRepSrcId = SRC.SalesRepSrcId
	,SalesRepId = SRC.SalesRepId
	,SurveySrcId = SRC.SurveySrcId
	,SurveyId = SRC.SurveyId
	,CoachSrcId = SRC.CoachSrcId
	,CoachId = SRC.CoachId
	,UserSrcId = SRC.UserSrcId
	,UserId = SRC.UserId
	,StartDate = SRC.StartDate
	,CreatedDate = SRC.CreatedDate
	,EndDate = SRC.EndDate
	,Score = SRC.Score
	,SurveyName = SRC.SurveyName
	,ManagerComment = SRC.ManagerComment
	,NotCompleted = SRC.NotCompleted
	,CurrencyIsoCode = SRC.CurrencyIsoCode
	,Language = SRC.Language
	,Status = SRC.Status
	,ReviewDate2 = SRC.ReviewDate2
	,ReviewDate3 = SRC.ReviewDate3
	,RecalledDatetime = SRC.RecalledDatetime
	,SentToEmployeeDatetime = SRC.SentToEmployeeDatetime
	,CompletedDatetime = SRC.CompletedDatetime
	,SubmittedDateTime = SRC.SubmittedDateTime
	,IsLocked = SRC.IsLocked
	,LastCoachingId = SRC.LastCoachingId
	,1stColorEnergy = SRC.1stColorEnergy
	,2ndColorEnergy = SRC.2ndColorEnergy
	,IsDeleted = SRC.IsDeleted
	,ExternalID = SRC.ExternalID
	,SystemModstamp = SRC.SystemModstamp
	,LastReferencedDate = SRC.LastReferencedDate
	,LastModifiedById = SRC.LastModifiedById
	,LastModifiedDate = SRC.LastModifiedDate
	,CreatedById = SRC.CreatedById
	,LastViewedDate = SRC.LastViewedDate
	,Source = SRC.Source
	,ETLDate = SRC.ETLDate
   ,DQ=NULL
   ,DQR=NULL 

WHEN NOT MATCHED THEN INSERT (
    SurveyTargetId
	,SurveyTargetSrcId
	,Country
	,AccountSrcId
	,AccountId
	,EmployeeSrcId
	,EmployeeId
	,SalesRepSrcId
	,SalesRepId
	,SurveySrcId
	,SurveyId
	,CoachSrcId
	,CoachId
	,UserSrcId
	,UserId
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
	,Source
	,ETLDate
    ,DQ
    ,DQR

	)
VALUES (
  SRC.SurveyTargetId
	,SRC.SurveyTargetSrcId
	,SRC.Country
	,SRC.AccountSrcId
	,SRC.AccountId
	,SRC.EmployeeSrcId
	,SRC.EmployeeId
	,SRC.SalesRepSrcId
	,SRC.SalesRepId
	,SRC.SurveySrcId
	,SRC.SurveyId
	,SRC.CoachSrcId
	,SRC.CoachId
	,SRC.UserSrcId
	,SRC.UserId
	,SRC.StartDate
	,SRC.CreatedDate
	,SRC.EndDate
	,SRC.Score
	,SRC.SurveyName
	,SRC.ManagerComment
	,SRC.NotCompleted
	,SRC.CurrencyIsoCode
	,SRC.Language
	,SRC.Status
	,SRC.ReviewDate2
	,SRC.ReviewDate3
	,SRC.RecalledDatetime
	,SRC.SentToEmployeeDatetime
	,SRC.CompletedDatetime
	,SRC.SubmittedDateTime
	,SRC.IsLocked
	,SRC.LastCoachingId
	,SRC.1stColorEnergy
	,SRC.2ndColorEnergy
	,SRC.IsDeleted
	,SRC.ExternalID
	,SRC.SystemModstamp
	,SRC.LastReferencedDate
	,SRC.LastModifiedById
	,SRC.LastModifiedDate
	,SRC.CreatedById
	,SRC.LastViewedDate
	,SRC.Source
	,SRC.ETLDate
  ,NULL
  ,NULL
	)