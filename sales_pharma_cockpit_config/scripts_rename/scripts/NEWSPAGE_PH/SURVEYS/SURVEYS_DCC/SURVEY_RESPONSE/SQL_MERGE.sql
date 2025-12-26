MERGE INTO $environment.questionResponse as TRG
USING survey_response as SRC
ON TRG.QuestionResponseSrcId = SRC.QuestionResponseSrcId and TRG.Source='$source' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
    QuestionResponseId = SRC.QuestionResponseId
	,QuestionResponseSrcId = SRC.QuestionResponseSrcId
    ,SalesRepId = SRC.SalesRepId
    ,SalesRepSrcId = SRC.SalesRepSrcId
    ,SalesTerritoryId = SRC.SalesTerritoryId
    ,SalesTerritorySrcId = SRC.SalesTerritorySrcId
    ,CallId = SRC.CallId
    ,CallSrcId = SRC.CallSrcId
    ,AccountId = SRC.AccountId
    ,AccountSrcId = SRC.AccountSrcId
	,Type = SRC.Type
	,Country = SRC.Country
	,Required = SRC.Required
	,SurveyQuestionSrcId = SRC.SurveyQuestionSrcId
	,SurveyQuestionId = SRC.SurveyQuestionId
	,ExternalId = SRC.ExternalId
	,MaxScore = SRC.MaxScore
	,Score = SRC.Score
	,SurveyTargetSrcId = SRC.SurveyTargetSrcId
	,SurveyTargetId = SRC.SurveyTargetId
	,MayEdit = SRC.MayEdit
	,InactiveCondition = SRC.InactiveCondition
	,IsDeleted = SRC.IsDeleted
	,IsLocked = SRC.IsLocked
	,Date = SRC.Date
	,CurrencyIsoCode = SRC.CurrencyIsoCode
	,SystemModstamp = SRC.SystemModstamp
	,SurveyResponse = SRC.SurveyResponse
    ,SurveyResponseCode = SRC.SurveyResponseCode
	,CreatedById = SRC.CreatedById
	,RecordTypeId = SRC.RecordTypeId
	,CreatedDate = SRC.CreatedDate
	,LastModifiedById = SRC.LastModifiedById
	,LastModifiedDate = SRC.LastModifiedDate
	,SourceFile = SRC.SourceFile
	,AdditionalComment = SRC.AdditionalComment
	,Source = SRC.Source
	,ETLDate = SRC.ETLDate
    ,DQ=NULL
    ,DQR=NULL 

WHEN NOT MATCHED THEN INSERT (
    QuestionResponseId
	,QuestionResponseSrcId
    ,SalesRepId
    ,SalesRepSrcId
    ,SalesTerritoryId
    ,SalesTerritorySrcId
    ,CallId
    ,CallSrcId
    ,AccountId
    ,AccountSrcId
	,Type
	,Country
	,Required
	,SurveyQuestionSrcId
	,SurveyQuestionId
	,ExternalId
	,MaxScore
	,Score
	,SurveyTargetSrcId
	,SurveyTargetId
	,MayEdit
	,InactiveCondition
	,IsDeleted
	,IsLocked
	,Date
	,CurrencyIsoCode
	,SystemModstamp
	,SurveyResponse
    ,SurveyResponseCode
	,CreatedById
	,RecordTypeId
	,CreatedDate
	,LastModifiedById
	,LastModifiedDate
	,SourceFile
	,AdditionalComment
	,Source
	,ETLDate
    ,DQ
    ,DQR)
VALUES (
   SRC.QuestionResponseId
	,SRC.QuestionResponseSrcId
    ,SRC.SalesRepId
    ,SRC.SalesRepSrcId	
    ,SRC.SalesTerritoryId
    ,SRC.SalesTerritorySrcId
    ,SRC.CallId
    ,SRC.CallSrcId
    ,SRC.AccountId
    ,SRC.AccountSrcId
	,SRC.Type
	,SRC.Country
	,SRC.Required
	,SRC.SurveyQuestionSrcId
	,SRC.SurveyQuestionId
	,SRC.ExternalId
	,SRC.MaxScore
	,SRC.Score
	,SRC.SurveyTargetSrcId
	,SRC.SurveyTargetId
	,SRC.MayEdit
	,SRC.InactiveCondition
	,SRC.IsDeleted
	,SRC.IsLocked
	,SRC.Date
	,SRC.CurrencyIsoCode
	,SRC.SystemModstamp
	,SRC.SurveyResponse
    ,SRC.SurveyResponseCode
	,SRC.CreatedById
	,SRC.RecordTypeId
	,SRC.CreatedDate
	,SRC.LastModifiedById
	,SRC.LastModifiedDate
	,SRC.SourceFile
	,SRC.AdditionalComment
	,SRC.Source
	,SRC.ETLDate
    ,NULL
    ,NULL)