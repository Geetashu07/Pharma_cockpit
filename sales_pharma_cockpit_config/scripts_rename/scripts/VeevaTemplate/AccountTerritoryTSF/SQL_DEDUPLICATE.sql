create or replace temporary view dedup_AccountTerritoryTSF AS

SELECT * FROM (

SELECT
ROW_NUMBER() OVER (PARTITION BY  Id,  DATE_ID ORDER BY date_inserted ASC) as ROWNUM
,Id
,IsDeleted
,Name
,CurrencyIsoCode
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey
,MayEdit
,IsLocked
,Account_vod__c as ExecAccountSrcId
,Address_vod__c
,Last_Activity_Date_vod__c
,My_Target_vod__c
,Mobile_ID_vod__c
,External_Id_vod__c
,Territory_vod__c as TerritoryName
,YTD_Activity_vod__c
,Preferred_Account_vod__c
,Allowed_Products_vod__c
,Target_Manager_QS__c
,Number_of_days_since_last_visit_QS__c
,RB_Target__c as RBTarget
,RB_Download_to_iRep__c
,date_inserted
,month_id
,date_id
,Source_Filename as SourceFile
,NULL as DQ
,NULL as DQR
FROM Land_AccountTerritoryTSF
) as x 

WHERE ROWNUM =1 