MERGE INTO $environment.sales_pharma_cockpit_gold.mart_survey_dim as TRG USING stage_survey_dim as SRC ON TRG.SurveyId = SRC.SurveyId
and TRG.Source = '$source'
and TRG.Country in $countries
and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE
SET
  SurveyId = SRC.SurveyId,
  SurveySrcId = SRC.SurveySrcId,
  SurveyDescription = SRC.SurveyDescription,
  StartDate = SRC.StartDate,
  EndDate = SRC.EndDate,
  Status = SRC.Status,
  Country = SRC.Country,
  Source = SRC.Source,
  CreatedDate = SRC.CreatedDate,
  ETLDate = SRC.ETLDate,
  LastModifiedDate = SRC.LastModifiedDate,
  SourceFile = SRC.SourceFile,
  DQ = NULL,
  DQR = NULL
  WHEN NOT MATCHED THEN
INSERT
  (
    SurveyId,
    SurveySrcId,
    SurveyDescription,
    StartDate,
    EndDate,
    Status,
    Country,
    Source,
    CreatedDate,
    ETLDate,
    LastModifiedDate,
    SourceFile,
    DQ,
    DQR
  )
VALUES
  (
    SRC.SurveyId,
    SRC.SurveySrcId,
    SRC.SurveyDescription,
    SRC.StartDate,
    SRC.EndDate,
    SRC.Status,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.ETLDate,
    SRC.LastModifiedDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );