MERGE INTO $environment.survey as TRG
USING survey_staging as SRC
ON TRG.SurveySrcID = SRC.SurveySrcID and TRG.Source='$source' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
    SurveyId  = SRC.SurveyId
   ,SurveySrcId  = SRC.SurveySrcId
   ,Country  = SRC.Country
   ,SalesRepId  = SRC.SalesRepId
   ,SalesRepSrcId  = SRC.SalesRepSrcId
   ,IsDeleted  = SRC.IsDeleted
   ,SurveyName  = SRC.SurveyName
   ,AssignmentType  = SRC.AssignmentType
   ,Channels  = SRC.Channels
   ,EndDate  = SRC.EndDate
   ,IsExpired  = SRC.IsExpired
   ,ExternalID  = SRC.ExternalID
   ,Language  = SRC.Language
   ,Lock  = SRC.Lock
   ,Opened  = SRC.Opened
   ,ExecProductSrcId  = SRC.ExecProductSrcId
   ,ExecProductId  = SRC.ExecProductId
   ,StartDate  = SRC.StartDate
   ,Status  = SRC.Status
   ,MaxScore  = SRC.MaxScore
   ,MinScore  = SRC.MinScore
   ,AccountTypes  = SRC.AccountTypes
   ,Autotarget  = SRC.Autotarget
   ,EnableEmployeeComment  = SRC.EnableEmployeeComment
   ,ProfilingSurvey  = SRC.ProfilingSurvey
   ,CalculateCustomScore  = SRC.CalculateCustomScore
   ,CurrencyIsoCode  = SRC.CurrencyIsoCode
   ,RecordTypeId  = SRC.RecordTypeId
   ,CreatedDate  = SRC.CreatedDate
   ,CreatedById  = SRC.CreatedById
   ,LastModifiedDate  = SRC.LastModifiedDate
   ,LastModifiedById  = SRC.LastModifiedById
   ,SourceFile = SRC.SourceFile
   ,SystemModstamp  = SRC.SystemModstamp
   ,MayEdit  = SRC.MayEdit
   ,IsLocked  = SRC.IsLocked
   ,LastViewedDate  = SRC.LastViewedDate
   ,LastReferencedDate  = SRC.LastReferencedDate
   ,dateInserted  = SRC.dateInserted
   ,Source  = SRC.Source
   ,ETLDate  = SRC.ETLDate
   ,DQ=NULL
   ,DQR=NULL

WHEN NOT MATCHED THEN INSERT (
    SurveyId
    ,SurveySrcId
    ,Country
    ,SalesRepId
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
    ,ExecProductId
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
    ,SourceFile
    ,SystemModstamp
    ,MayEdit
    ,IsLocked
    ,LastViewedDate
    ,LastReferencedDate
    ,dateInserted
    ,Source
    ,ETLDate
    ,DQ
    ,DQR)
VALUES (
   SRC.SurveyId
  ,SRC.SurveySrcId
  ,SRC.Country
  ,SRC.SalesRepId
  ,SRC.SalesRepSrcId
  ,SRC.IsDeleted
  ,SRC.SurveyName
  ,SRC.AssignmentType
  ,SRC.Channels
  ,SRC.EndDate
  ,SRC.IsExpired
  ,SRC.ExternalID
  ,SRC.Language
  ,SRC.Lock
  ,SRC.Opened
  ,SRC.ExecProductSrcId
  ,SRC.ExecProductId
  ,SRC.StartDate
  ,SRC.Status
  ,SRC.MaxScore
  ,SRC.MinScore
  ,SRC.AccountTypes
  ,SRC.Autotarget
  ,SRC.EnableEmployeeComment
  ,SRC.ProfilingSurvey
  ,SRC.CalculateCustomScore
  ,SRC.CurrencyIsoCode
  ,SRC.RecordTypeId
  ,SRC.CreatedDate
  ,SRC.CreatedById
  ,SRC.LastModifiedDate
  ,SRC.LastModifiedById
  ,SRC.SourceFile
  ,SRC.SystemModstamp
  ,SRC.MayEdit
  ,SRC.IsLocked
  ,SRC.LastViewedDate
  ,SRC.LastReferencedDate
  ,SRC.dateInserted
  ,SRC.Source
  ,SRC.ETLDate
  ,NULL
  ,NULL)