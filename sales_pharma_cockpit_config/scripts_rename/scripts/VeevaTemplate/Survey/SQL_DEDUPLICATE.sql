Create or replace temporary view dedup_survey AS
SELECT * FROM (
Select
 row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM
,Id as SurveySrcId
,Country_Code__c as Country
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
,Enable_Employee_Comment_vod__c as EnableEmployeeComment
,RB_Profiling_Survey__c as ProfilingSurvey
,RB_HCP_Calculate_Custom_Score__c as CalculateCustomScore
,CurrencyIsoCode as CurrencyIsoCode 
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