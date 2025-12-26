create or replace temporary view dedup_surveyTarget_1 AS
SELECT * FROM (
Select
 row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM
,Id AS SurveyTargetSrcId
-- ,Country_Code__c AS Country
,Account_vod__c AS AccountSrcId
,Employee_vod__c AS EmployeeSrcId
,OwnerId AS SalesRepSrcId
,Survey_vod__c AS SurveySrcId
,Start_Date_vod__c AS StartDate
,CreatedDate AS CreatedDate
,End_Date_vod__c AS EndDate
,Score_vod__c AS Score
,Name AS SurveyName
,NULL AS ManagerComment -- ,RB_HCP_Manager_Comment__c AS ManagerComment
,Not_Completed_vod__c AS NotCompleted
,NULL AS CurrencyIsoCode-- ,CurrencyIsoCode AS CurrencyIsoCode
,Language_vod__c AS Language
,Coach_vod__c AS CoachSrcId
,Status_vod__c AS Status
,NULL AS ReviewDate2-- ,RB_Review_Date_2__c AS ReviewDate2
,NULL AS ReviewDate3-- ,RB_Review_Date_3__c AS ReviewDate3
,NULL AS RecalledDatetime-- ,Recalled_Datetime_vod__c AS RecalledDatetime
,Sent_To_Employee_Datetime_vod__c as SentToEmployeeDatetime
,Completed_Datetime_vod__c as CompletedDatetime
,User_vod__c AS UserSrcId
,Submitted_DateTime_vod__c AS SubmittedDateTime
,IsLocked AS IsLocked
,NULL AS LastCoachingId-- ,RB_HCP_Last_Coaching_Id__c AS LastCoachingId
,NULL AS 1stColorEnergy-- ,RB_HCP_1st_Color_Energy__c AS 1stColorEnergy
,NULL AS 2ndColorEnergy-- ,RB_HCP_2nd_Color_Energy__c AS 2ndColorEnergy
,IsDeleted AS IsDeleted
,External_ID_vod__c AS ExternalID
,SystemModstamp AS SystemModstamp
,LastReferencedDate AS LastReferencedDate
,LastModifiedById AS LastModifiedById
,LastModifiedDate AS LastModifiedDate
,CreatedById AS CreatedById
,LastViewedDate AS LastViewedDate
FROM LAND_surveyTarget) as x
WHERE ROWNUM=1



;

Create or replace temporary view dedup_surveyTarget AS
SELECT t2.country,t1.*  
FROM dedup_surveyTarget_1 t1
LEFT JOIN (SELECT DISTINCT country, salesrepsrcid 
          FROM $environment.sales_pharma_cockpit_gold.mart_salesrep_2 
          WHERE source ='$source') t2
ON t1.SalesRepSrcId = t2.salesrepsrcid