create or replace temporary view staging_sentemail as    
select
    concat("Veeva_",Country,"_",SendEmailSrcId) as SendEmailId,
    SendEmailSrcId,
    RecordTypeIdSentEmail,
    Country,
    SalesRepSrcId,
    concat("Veeva_",Country,"_",SalesRepSrcId) as SalesRepId,
    st.SalesTerritoryId,
    st.SalesTerritorySrcId,
    SenderEmailAddress,
	date_format(cast(EmailSentDateKey as TIMESTAMP), 'yyyyMMdd') AS EmailSentDateKey,
    IsDeleted,
    ExecAccountSrcId,
    concat("Veeva_",Country,"_",ExecAccountSrcId) as ExecAccountId,
    PersonEmailAddress,
    ExecProductGroupSrcId,
    concat("Veeva_",Country,"_",ExecProductGroupSrcId) as ExecProductGroupId,
    ExecProductSrcId,
    concat("Veeva_",Country,"_",ExecProductSrcId) as ExecProductId,
    Status,
    ValidConsentExists,
    LastOpenDate,
    Name,
    CurrencyIsoCode,
    CreatedDate,
    LastModifiedDate,
    CASE WHEN Open_Count_vod__c > 0 THEN true else false end as Opened,
    Product_Display_vod__c,
    Open_Count_vod__c,
    cast("Veeva" as STRING) as Source,
    SourceFile,
    current_timestamp() as ETLDate,
    CASE WHEN Clicked_Custom__c =1 THEN true else false end as Clicked,
	EmailTemplateSrcId
FROM dedup_sentemail
LEFT JOIN (SELECT distinct territoryname, SalesTerritorySrcId,  SalesTerritoryId
            FROM $environment.sales_pharma_cockpit_gold.mart_salesterritory_2
            where source = 'Veeva' 
            and country in $countries) AS st
ON dedup_sentemail.Territory = st.territoryname
where Country in $countries