create or replace temporary view staging_uniqueuserterritoryhistory
as
select * from 
(
SELECT
    a.SendEmailId,
    a.SendEmailSrcId,
    a.Country,
    a.SalesRepSrcId,
    a.SalesRepId,
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.SenderEmailAddress,
    a.EmailSentDateKey,
    a.IsDeleted,
    a.ExecAccountSrcId,
    a.ExecAccountId,
    a.PersonEmailAddress,
    a.ExecProductGroupSrcId,
    a.ExecProductGroupId,
    a.ExecProductSrcId,
    a.ExecProductId,
    a.Status,
    a.ValidConsentExists,
    a.LastOpenDate,
    a.Name,
    a.CurrencyIsoCode,
    a.CreatedDate,
    a.LastModifiedDate,
    a.Opened,
    a.Product_Display_vod__c,
    a.Open_Count_vod__c,
    a.Source,
    a.SourceFile,
    a.ETLDate,
    a.Clicked,
    coalesce(r.Name, "-1") as RecordTypeSentEmail,
    coalesce(c.Name, "-1") as  RecordTypeTemplateEmail,
	coalesce(b.Name, "-1") as EmailTemplateName--,
--t1.UserTerritoryId,
--ROW_NUMBER() OVER(PARTITION by a.SendEmailId, a.SalesRepId ORDER BY t1.UserTerritoryId desc) as rn
from 
staging_sentemail as a 
left join staging_emailtemplate as b on a.EmailTemplateSrcId=b.EmailTemplateSrcId
LEFT JOIN staging_recordtype as r on a.RecordTypeIdSentEmail = r.Id
LEFT JOIN staging_recordtype as c on b.RecordTypeIdEmailTemplate = c.Id

--LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_UserTerritoryHistory t1 
--on a.SalesRepId = t1.SalesRepId
--and a.EmailSentDateKey >= coalesce(t1.startdate,0) 
--and a.EmailSentDateKey <= coalesce(t1.enddate,99999999) 
--and t1.Source = 'Veeva' 
--and t1.Country in $countries


)
--where rn=1
;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_sentemail as TRG
USING 
(select * from (
select *, row_number() OVER (PARTITION BY SendEmailId ORDER BY LastModifiedDate desc) as row_num from staging_uniqueuserterritoryhistory)
where row_num = 1)
as SRC
ON TRG.SendEmailSrcId = SRC.SendEmailSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
    SendEmailId=SRC.SendEmailId,
    SendEmailSrcId=SRC.SendEmailSrcId,
    Country=SRC.Country,
    SalesRepSrcId=SRC.SalesRepSrcId,
    SalesRepId=SRC.SalesRepId,
    SalesTerritoryId=SRC.SalesTerritoryId,
    SalesTerritorySrcId=SRC.SalesTerritorySrcId,
    SenderEmailAddress=SRC.SenderEmailAddress,
    EmailSentDateKey=SRC.EmailSentDateKey,
    IsDeleted=SRC.IsDeleted,
    ExecAccountSrcId=SRC.ExecAccountSrcId,
    ExecAccountId=SRC.ExecAccountId,
    PersonEmailAddress=SRC.PersonEmailAddress,
    ExecProductGroupSrcId=SRC.ExecProductGroupSrcId,
    ExecProductGroupId=SRC.ExecProductGroupId,
    ExecProductSrcId=SRC.ExecProductSrcId,
    ExecProductId=SRC.ExecProductId,
    Status=SRC.Status,
    ValidConsentExists=SRC.ValidConsentExists,
    LastOpenDate=SRC.LastOpenDate,
    Name=SRC.Name,
    CurrencyIsoCode=SRC.CurrencyIsoCode,
    CreatedDate=SRC.CreatedDate,
    LastModifiedDate=SRC.LastModifiedDate,
    Opened = SRC.Opened,
    Product_Display_vod__c=SRC.Product_Display_vod__c,
    Open_Count_vod__c=SRC.Open_Count_vod__c,
    Source=SRC.Source,
    SourceFile=SRC.SourceFile,
    ETLDate=SRC.ETLDate,
    Clicked = SRC.Clicked,
     RecordTypeSentEmail = SRC.RecordTypeSentEmail,
    RecordTypeTemplateEmail = SRC.RecordTypeTemplateEmail,
	EmailTemplateName=SRC.EmailTemplateName,
   
	--UserTerritoryId=SRC.UserTerritoryId,
DQ=NULL,
DQR=NULL

WHEN NOT MATCHED THEN INSERT (
    SendEmailId,
    SendEmailSrcId,
    Country,
    SalesRepSrcId,
    SalesRepId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    SenderEmailAddress,
    EmailSentDateKey,
    IsDeleted,
    ExecAccountSrcId,
    ExecAccountId,
    PersonEmailAddress,
    ExecProductGroupSrcId,
    ExecProductGroupId,
    ExecProductSrcId,
    ExecProductId,
    Status,
    ValidConsentExists,
    LastOpenDate,
    Name,
    CurrencyIsoCode,
    CreatedDate,
    LastModifiedDate,
    Opened,
    Product_Display_vod__c,
    Open_Count_vod__c,
    Source,
    SourceFile,
    ETLDate,
    Clicked,
    RecordTypeSentEmail,
    RecordTypeTemplateEmail,
	EmailTemplateName,
	--UserTerritoryId,
DQ,
DQR

	)
VALUES (
    SRC.SendEmailId,
    SRC.SendEmailSrcId,
    SRC.Country,
    SRC.SalesRepSrcId,
    SRC.SalesRepId,
    SRC.SalesTerritoryId,
    SRC.SalesTerritorysrcId,
    SRC.SenderEmailAddress,
    SRC.EmailSentDateKey,
    SRC.IsDeleted,
    SRC.ExecAccountSrcId,
    SRC.ExecAccountId,
    SRC.PersonEmailAddress,
    SRC.ExecProductGroupSrcId,
    SRC.ExecProductGroupId,
    SRC.ExecProductSrcId,
    SRC.ExecProductId,
    SRC.Status,
    SRC.ValidConsentExists,
    SRC.LastOpenDate,
    SRC.Name,
    SRC.CurrencyIsoCode,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.Opened,
    SRC.Product_Display_vod__c,
    SRC.Open_Count_vod__c,
    SRC.Source,
    SRC.SourceFile,
    SRC.ETLDate,
    SRC.Clicked,
    SRC.RecordTypeSentEmail,
    SRC.RecordTypeTemplateEmail,
	SRC.EmailTemplateName,
	--SRC.UserTerritoryId,
	NULL,
	NULL
	)