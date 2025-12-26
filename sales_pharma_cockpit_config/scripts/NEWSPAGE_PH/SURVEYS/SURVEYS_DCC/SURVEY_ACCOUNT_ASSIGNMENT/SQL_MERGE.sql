MERGE INTO $environment.sales_pharma_cockpit_gold.mart_surveyaccountassignment as TRG USING stage_surveyaccountassignment as SRC ON TRG.SurveyId = SRC.SurveyId
and TRG.ExecAccountId = SRC.ExecAccountId
and TRG.Source = '$source'
and TRG.Country in $countries
and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  SurveyId = SRC.SurveyId,
  SurveySrcId = SRC.SurveySrcId,
  ExecAccountId = SRC.ExecAccountId,
  ExecAccountSrcId = SRC.ExecAccountSrcId,
  Country = SRC.Country,
  Source = SRC.Source,
  CreatedDate = SRC.CreatedDate,
  LastModifiedDate = SRC.LastModifiedDate,
  ETLDate = SRC.ETLDate,
  SourceFile = SRC.SourceFile,
  DQ = NULL,
  DQR = NULL
  WHEN NOT MATCHED THEN
INSERT
  (
    SurveyId,
    SurveySrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Country,
    Source,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    SourceFile,
    DQ,
    DQR
  )
VALUES
  (
    SRC.SurveyId,
    SRC.SurveySrcId,
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );