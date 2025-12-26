create or replace temporary view dedup_AccountTerritoryTSF AS

SELECT * FROM (
SELECT
ROW_NUMBER() OVER (PARTITION BY  Id,  DATE_ID ORDER BY date_inserted ASC ) as ROWNUM
,Id
,IsDeleted
,Name
,RecordTypeId
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey
,LastActivityDate
,MayEdit
,IsLocked
,LastViewedDate
,LastReferencedDate
,ConnectionReceivedId
,ConnectionSentId
,Account_vod__c as ExecAccountSrcId
,Address_vod__c
,Last_Activity_Date_vod__c
,My_Target_vod__c
,Route_vod__c
,Mobile_ID_vod__c
,External_Id_vod__c
,Territory_vod__c as TerritoryName
,NULL as RBTarget
,YTD_Activity_vod__c
,Preferred_Account_vod__c
,Allowed_Products_vod__c
,Vacant_Coverage_mjn__c
,DME_mjn__c
,Rep_Type_MJN__c
,Shared_Account_MJN__c
,Primary_User_MJN__c
,On_Call_mjn__c
,Rep_Self_Aligned_Date_mjn__c
,Delete_for_Alignment_mjn__c
,Region_mjn__c
,District_mjn__c
,HCP_Last_Activity_GT_Check_mjn__c
,Special_Initiative_mjn__c
,On_Call_Territory_mjn__c
,date_inserted
,month_id
,date_id
,Source_Filename as SourceFile
,NULL as DQ
,NULL as DQR
FROM Land_AccountTerritoryTSF
) as x 

WHERE ROWNUM =1 