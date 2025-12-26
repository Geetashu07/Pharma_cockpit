CREATE OR REPLACE TEMPORARY VIEW newspage_ph_dcc_survey_question_parent_dedup AS
SELECT *
FROM 
  (SELECT *, ROW_NUMBER() OVER(PARTITION BY CompanyCode, SrvyCd, QuesCd ORDER BY date_id DESC) AS RN_survey
  FROM newspage_ph_dcc_header)
WHERE RN_survey = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_dcc_survey_question_child_dedup AS
SELECT *
FROM 
  (SELECT *, ROW_NUMBER() OVER(PARTITION BY CompanyCode, SrvyCd, QuesCd, SubCd ORDER BY date_id DESC) AS RN_survey
  FROM newspage_ph_dcc_header)
WHERE RN_survey = 1;

CREATE OR REPLACE TEMPORARY VIEW survey_question AS
SELECT -- parent questions
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', ''), QuesCd) AS SurveyQuestionId,
  CONCAT_WS('_', SrvyCd, QuesCd) AS SurveyQuestionSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', '')) AS SurveyId,  
  SrvyCd AS SurveySrcId,
  CompanyCode AS Country,
  'Newspage_PH' AS Source,
  NULL AS CalculationField,
  NULL AS CreatedById,
  NULL AS CurrencyIsoCode,
  NULL AS ExternalID,
  NULL AS HCPLevel,
  NULL AS IsCoachingObjectiveQuestion,
  NULL AS IsLocked,
  NULL AS LastModifiedById,
  MaxVal AS MaxScore,
  NULL AS MayEdit,
  MinVal AS MinScore,
  NULL AS Name,
  NULL AS ParentSurveyQuestionId,
  NULL AS ParentSurveyQuestionSrcId,
  NULL AS Question,
  NULL AS QuestionOrder,
  AnsType AS QuestionType,
  NULL AS QuestionTypeDesc,
  GrpCd AS QuestionGroupCode,
  GrpDesc AS QuestionGroupDesc,
  NULL AS RecordTypeId,
  NULL AS Required,
  NULL AS ResponseChoice,
  NULL AS SourceID,
  QuesCd AS SurveyQuestionCode,
  QuesDesc AS SurveyQuestion,
  NULL AS SystemModstamp,
  CURRENT_TIMESTAMP() as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) as LastModifiedDate,
  SourceFile
FROM newspage_ph_dcc_survey_question_parent_dedup
WHERE QuesCd IS NOT NULL
  UNION ALL
SELECT -- child questions
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', ''), QuesCd, SubCd) AS SurveyQuestionId,
  CONCAT_WS('_', SrvyCd, QuesCd, SubCd) AS SurveyQuestionSrcId,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', '')) AS SurveyId,  
  SrvyCd AS SurveySrcId,
  CompanyCode AS Country,
  'Newspage_PH' AS Source,
  NULL AS CalculationField,
  NULL AS CreatedById,
  NULL AS CurrencyIsoCode,
  NULL AS ExternalID,
  NULL AS HCPLevel,
  NULL AS IsCoachingObjectiveQuestion,
  NULL AS IsLocked,
  NULL AS LastModifiedById,
  MaxVal AS MaxScore,
  NULL AS MayEdit,
  MinVal AS MinScore,
  NULL AS Name,
  CONCAT_WS('_', 'Newspage_PH', CompanyCode, REPLACE(SrvyCd, ' ', ''), QuesCd) AS ParentSurveyQuestionId,
  CONCAT_WS('_', SrvyCd, QuesCd) AS ParentSurveyQuestionSrcId,
  NULL AS Question,
  SubSeq AS QuestionOrder,
  AnsType AS QuestionType,
  NULL AS QuestionTypeDesc,
  GrpCd AS QuestionGroupCode,
  GrpDesc AS QuestionGroupDesc,
  NULL AS RecordTypeId,
  NULL AS Required,
  NULL AS ResponseChoice,
  NULL AS SourceID,
  SubCd AS SurveyQuestionCode,
  SubDesc AS SurveyQuestion,
  NULL AS SystemModstamp,
  CURRENT_TIMESTAMP() as CreatedDate,
  current_timestamp() AS ETLDate, 
  false AS IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) as LastModifiedDate,
  SourceFile
FROM newspage_ph_dcc_survey_question_child_dedup
WHERE QuesCd IS NOT NULL AND SubCd IS NOT NULL