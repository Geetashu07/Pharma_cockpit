create or replace temporary view dedup_surveyQuestion AS
SELECT * FROM (
Select
 row_number() OVER (PARTITION BY (sq.Id) ORDER BY sq.SystemModstamp DESC, sq.date_inserted DESC) as ROWNUM
,sq.Id AS SurveyQuestionSrcId
,s.country as Country
,NULL AS ParentSurveyQuestionSrcId
,sq.Required_vod__c AS Required
,sq.Answer_Choice_vod__c AS ResponseChoice
,sq.External_ID_vod__c AS ExternalID
,NULL AS QuestionType-- ,sq.RB_HCP_Type__c AS QuestionType
,NULL AS QuestionTypeDesc-- ,sq.RB_HCP_Text__c AS QuestionTypeDesc
,NULL AS HCPLevel-- ,sq.RB_HCP_Level__c AS HCPLevel
,NULL AS CalculationField --,sq.RB_HCP_Calculation_Field__c AS CalculationField
,sq.Survey_vod__c AS SurveySrcId
,sq.MayEdit AS MayEdit
,sq.Max_Score_vod__c AS MaxScore
,sq.Min_Score_vod__c AS MinScore
,sq.Text_vod__c AS SurveyQuestion
,sq.Order_vod__c AS QuestionOrder
,NULL AS IsCoachingObjectiveQuestion -- ,sq.RB_HCP_Is_Coaching_Objective_Question__c AS IsCoachingObjectiveQuestion
,sq.IsLocked AS IsLocked
,NULL AS CurrencyIsoCode --,sq.CurrencyIsoCode AS CurrencyIsoCode
,sq.SystemModstamp AS SystemModstamp
,sq.CreatedById AS CreatedById
,sq.RecordTypeId AS RecordTypeId
,sq.IsDeleted AS IsDeleted
,sq.CreatedDate AS CreatedDate
,sq.Source_ID_vod__c AS SourceID
,sq.Question_vod__c AS Question
,sq.LastModifiedDate AS LastModifiedDate
,sq.LastModifiedById AS LastModifiedById


FROM LAND_surveyQuestion sq
LEFT JOIN (SELECT surveySrcId, Country
            FROM $environment.sales_pharma_cockpit_gold.mart_Survey
            WHERE source ='$source') s

on sq.Survey_vod__c = s.SurveySrcId) 
WHERE ROWNUM=1