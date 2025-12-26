create or replace temporary view dedup_questionResponse AS
SELECT * FROM (
Select
 row_number() OVER (PARTITION BY (qr.Id) ORDER BY qr.SystemModstamp DESC) as ROWNUM
,qr.Id AS QuestionResponseSrcId
,qr.Type_vod__c AS Type
,s.Country
,qr.Required_vod__c AS Required
,qr.Survey_Question_vod__c AS SurveyQuestionSrcId
,qr.External_ID_vod__c AS ExternalId
,qr.Max_Score_vod__c AS MaxScore
,qr.Score_vod__c AS Score
,qr.Survey_Target_vod__c AS SurveyTargetSrcId
,qr.MayEdit AS MayEdit
,qr.Inactive_Condition_vod__c AS InactiveCondition
,qr.IsDeleted AS IsDeleted
,qr.IsLocked AS IsLocked
,qr.Date_vod__c AS Date
,qr.CurrencyIsoCode AS CurrencyIsoCode
,qr.SystemModstamp AS SystemModstamp
,qr.Response_vod__c AS SurveyResponse
,qr.CreatedById AS CreatedById
,qr.RecordTypeId AS RecordTypeId
,qr.CreatedDate AS CreatedDate
,qr.LastModifiedById AS LastModifiedById
,qr.LastModifiedDate AS LastModifiedDate
,qr.Text_vod__c AS AdditionalComment

FROM LAND_questionResponse qr 
left join $environment.sales_pharma_cockpit_gold.mart_surveyTarget s on qr.Survey_Target_vod__c = s.SurveyTargetSrcId) 
WHERE ROWNUM=1
