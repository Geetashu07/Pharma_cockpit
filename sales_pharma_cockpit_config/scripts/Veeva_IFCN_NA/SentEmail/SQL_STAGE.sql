create or replace temporary view staging_sentemail as    
select
    concat("Veeva_IFCN_NA_",c.Country,"_",SendEmailSrcId) as SendEmailId,
    SendEmailSrcId,
    RecordTypeIdSentEmail,
    c.Country,
    SalesRepSrcId,
    concat("Veeva_IFCN_NA_",c.Country,"_",SalesRepSrcId) as SalesRepId,
    st.SalesTerritoryId,
    st.SalesTerritorySrcId,
    SenderEmailAddress,
	date_format(cast(EmailSentDateKey as TIMESTAMP), 'yyyyMMdd') AS EmailSentDateKey,
    IsDeleted,
    ExecAccountSrcId,
    concat("Veeva_IFCN_NA_",c.Country,"_",ExecAccountSrcId) as ExecAccountId,
    PersonEmailAddress,
    ExecProductGroupSrcId,
    concat("Veeva_IFCN_NA_",c.Country,"_",ExecProductGroupSrcId) as ExecProductGroupId,
    ExecProductSrcId,
    concat("Veeva_IFCN_NA_",c.Country,"_",ExecProductSrcId) as ExecProductId,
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
    cast("Veeva_IFCN_NA" as STRING) as Source,
    SourceFile,
    current_timestamp() as ETLDate,
    CASE WHEN Clicked_Custom__c =1 THEN true else false end as Clicked,
	EmailTemplateSrcId
FROM dedup_sentemail a 
join ( 

Select * From
(Select  AccountSrcId, Source, Country,row_number() OVER (PARTITION BY (AccountSrcId) ORDER BY ETLDate DESC) as ROWNUM 
from $environment.sales_pharma_cockpit_gold.mart_Address)  
Where ROWNUM = 1) 

as c
on a.ExecAccountSrcId =  c.AccountSrcId

LEFT JOIN (SELECT distinct territoryname, SalesTerritorySrcId,  SalesTerritoryId
            FROM  $environment.sales_pharma_cockpit_gold.mart_SalesTerritory_2
            where source = 'Veeva_IFCN_NA' 
            and country in $countries) AS st
ON a.Territory = st.territoryname
 Where c.Source = "Veeva_IFCN_NA" and  c.Country in $countries
