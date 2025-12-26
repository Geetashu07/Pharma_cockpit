create or replace temporary view dedup_sentemail AS
SELECT * FROM (
Select
    row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
    Id AS SendEmailSrcId,
     RecordTypeId as RecordTypeIdSentEmail,
    NULL AS Country, --RB_Country_Code__c
    OwnerId as SalesRepSrcId,
    Territory_vod__c as Territory,
    Sender_Email_vod__c as SenderEmailAddress,
    Email_Sent_Date_vod__c as EmailSentDateKey,
    IsDeleted as IsDeleted,
    Account_vod__c as ExecAccountSrcId,
    Account_Email_vod__c as PersonEmailAddress,
    Detail_Group_vod__c as ExecProductGroupSrcId,
    Product_vod__c as ExecProductSrcId,
    Status_vod__c as Status,
    Valid_Consent_Exists_vod__c as ValidConsentExists,
    Last_Open_Date_vod__c as LastOpenDate,
    Name as Name,
    NULL as CurrencyIsoCode,
    CreatedDate as CreatedDate,
    LastModifiedDate as LastModifiedDate,
    SystemModstamp as SystemModstamp,
    Opened_vod__c as Opened_vod__c,
    Product_Display_vod__c as Product_Display_vod__c,
    Open_Count_vod__c as Open_Count_vod__c,
    CASE WHEN Click_Count_vod__c > 0 THEN 1 ELSE 0 END as Clicked_Custom__c, --Clicked_Custom__c 
    Source_Filename as SourceFile,
	Approved_Email_Template_vod__c as EmailTemplateSrcId
FROM LAND_sentemail  ) as x
WHERE ROWNUM = 1