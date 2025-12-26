MERGE INTO $environment.surveyQuestion as TRG
USING 
staging_surveyQuestion
as SRC
ON TRG.SurveyQuestionSrcID = SRC.SurveyQuestionSrcID and TRG.Source='$source' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
    SurveyQuestionId = SRC.SurveyQuestionId
	,SurveyQuestionSrcId = SRC.SurveyQuestionSrcId
	,country = SRC.country
	,ParentSurveyQuestionId = SRC.ParentSurveyQuestionId
	,ParentSurveyQuestionSrcId = SRC.ParentSurveyQuestionSrcId
	,Required = SRC.Required
	,ResponseChoice = SRC.ResponseChoice
	,ExternalID = SRC.ExternalID
	,QuestionType = SRC.QuestionType
	,QuestionTypeDesc = SRC.QuestionTypeDesc
	,HCPLevel = SRC.HCPLevel
	,CalculationField = SRC.CalculationField
	,SurveyId = SRC.SurveyId
	,SurveySrcId = SRC.SurveySrcId
	,MayEdit = SRC.MayEdit
	,MaxScore = SRC.MaxScore
	,MinScore = SRC.MinScore
	,SurveyQuestion = SRC.SurveyQuestion
	,QuestionOrder = SRC.QuestionOrder
	,IsCoachingObjectiveQuestion = SRC.IsCoachingObjectiveQuestion
	,IsLocked = SRC.IsLocked
	,CurrencyIsoCode = SRC.CurrencyIsoCode
	,SystemModstamp = SRC.SystemModstamp
	,CreatedById = SRC.CreatedById
	,RecordTypeId = SRC.RecordTypeId
	,IsDeleted = SRC.IsDeleted
	,CreatedDate = SRC.CreatedDate
	,SourceID = SRC.SourceID
	,Question = SRC.Question
	,LastModifiedDate = SRC.LastModifiedDate
	,LastModifiedById = SRC.LastModifiedById
	,Source = SRC.Source
	,ETLDate = SRC.ETLDate
   ,DQ=NULL
   ,DQR=NULL 

WHEN NOT MATCHED THEN INSERT (
    SurveyQuestionId
	,SurveyQuestionSrcId
	,country
	,ParentSurveyQuestionId
	,ParentSurveyQuestionSrcId
	,Required
	,ResponseChoice
	,ExternalID
	,QuestionType
	,QuestionTypeDesc
	,HCPLevel
	,CalculationField
	,SurveyId
	,SurveySrcId
	,MayEdit
	,MaxScore
	,MinScore
	,SurveyQuestion
	,QuestionOrder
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
	,Source
	,ETLDate
    ,DQ
    ,DQR

	)
VALUES (
  SRC.SurveyQuestionId
	,SRC.SurveyQuestionSrcId
	,SRC.country
	,SRC.ParentSurveyQuestionId
	,SRC.ParentSurveyQuestionSrcId
	,SRC.Required
	,SRC.ResponseChoice
	,SRC.ExternalID
	,SRC.QuestionType
	,SRC.QuestionTypeDesc
	,SRC.HCPLevel
	,SRC.CalculationField
	,SRC.SurveyId
	,SRC.SurveySrcId
	,SRC.MayEdit
	,SRC.MaxScore
	,SRC.MinScore
	,SRC.SurveyQuestion
	,SRC.QuestionOrder
	,SRC.IsCoachingObjectiveQuestion
	,SRC.IsLocked
	,SRC.CurrencyIsoCode
	,SRC.SystemModstamp
	,SRC.CreatedById
	,SRC.RecordTypeId
	,SRC.IsDeleted
	,SRC.CreatedDate
	,SRC.SourceID
	,SRC.Question
	,SRC.LastModifiedDate
	,SRC.LastModifiedById
	,SRC.Source
	,SRC.ETLDate
  ,NULL
  ,NULL
	)