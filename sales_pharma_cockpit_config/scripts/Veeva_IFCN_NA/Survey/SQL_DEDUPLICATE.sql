Create or replace temporary view dedup_survey_1 AS
SELECT * FROM (
Select
 row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM
,Id as SurveySrcId
-- ,Country_Code__c as Country
,OwnerId	as SalesRepSrcId
,IsDeleted as IsDeleted
,Name as SurveyName
,Assignment_Type_vod__c as AssignmentType
,Channels_vod__c as Channels
,End_Date_vod__c as EndDate
,Expired_vod__c as IsExpired
,External_ID_vod__c as ExternalID
,Language_vod__c as Language
,Lock_vod__c as `Lock`
,Open_vod__c as Opened
,Product_vod__c as  ExecProductSrcId
,Start_Date_vod__c as StartDate
,Status_vod__c as Status
,Max_Score_vod__c as MaxScore
,Min_Score_vod__c as MinScore
,Account_Types_vod__c as AccountTypes
,Autotarget_vod__c AS Autotarget
,NULL AS EnableEmployeeComment-- ,Enable_Employee_Comment_vod__c as EnableEmployeeComment
,NULL AS ProfilingSurvey-- ,RB_Profiling_Survey__c as ProfilingSurvey
,NULL AS CalculateCustomScore-- ,RB_HCP_Calculate_Custom_Score__c as CalculateCustomScore
,NULL AS CurrencyIsoCode-- ,CurrencyIsoCode as CurrencyIsoCode 
,RecordTypeId as RecordTypeId
,CreatedDate as CreatedDate
,CreatedById as CreatedById
,LastModifiedDate as LastModifiedDate
,LastModifiedById as LastModifiedById
,SystemModstamp as SystemModstamp
,MayEdit as MayEdit
,IsLocked as IsLocked
,LastViewedDate as LastViewedDate
,LastReferencedDate as LastReferencedDate
,date_inserted as dateInserted

FROM LAND_survey ) as x
WHERE ROWNUM =1 

;

Create or replace temporary view dedup_survey AS
SELECT t2.country,t1.*  
FROM dedup_survey_1 t1
LEFT JOIN (SELECT DISTINCT country, salesrepsrcid 
          FROM $environment.sales_pharma_cockpit_gold.mart_salesrep_2 
          WHERE source ='$source') t2
ON t1.SalesRepSrcId = t2.salesrepsrcid