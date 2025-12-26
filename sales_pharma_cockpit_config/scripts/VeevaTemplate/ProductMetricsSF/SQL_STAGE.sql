CREATE OR REPLACE TEMP VIEW stage_productmetrics AS
SELECT *,
    sha1(CONCAT_WS('_', ProdMetricsSrcId,
                    ExecPersonSrcId,
                    RB_Brand_Advocacy,
                    Stage1_BrandAdvocacy,
                    Stage2_BrandAdvocacy,
                    Stage3_BrandAdvocacy,
                    Stage4_BrandAdvocacy,
                    ProductGroupSrcId,
                    BrandPotential,
                    BTR1,
                    BTR2,
                    BTR3,
                    LastModifiedDate)) AS hashKey,
    sha1(CONCAT_WS('_', ProdMetricsSrcId,
                    ExecPersonSrcId,
                    RB_Brand_Advocacy,
                    Stage1_BrandAdvocacy,
                    Stage2_BrandAdvocacy,
                    Stage3_BrandAdvocacy,
                    Stage4_BrandAdvocacy,
                    ProductGroupSrcId,
                    BrandPotential,
                    BTR1,
                    BTR2,
                    BTR3))  AS semanticHashKey
FROM dedup_productmetrics
;


CREATE OR REPLACE TEMP VIEW startEnd AS
--Use earliest last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey, DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(DATE_ID)  AS EndDate
FROM stage_productmetrics
GROUP BY HashKey
;



create or replace temporary view merge_stage as
Select 
s.ProdMetricsSrcId
,s.IsDeleted
,s.Name
,s.CurrencyIsoCode
,s.CreatedDate
,s.CreatedById
,s.LastModifiedDate
,s.LastModifiedById
,s.ExecPersonSrcId
,s.Awareness
,s.Selling_Stage
,s.Formulary_Status
,s.Movement
,s.ProductGroupSrcId
,s.Segment
,s.Speaker_Skills
,s.Investigator_Readiness
,s.Engagements
,s.External_ID
,s.Decile
,s.Adoption_Level
,s.Detail_Group
,s.Clinical_Trials_Expertise
,s.Investigator_smb
,s.Formulary_Inclusion_Steps
,s.Potential
,s.Location
,s.BrandPotential
,s.RB_Brand_Advocacy
,s.Stage1_BrandAdvocacy
,s.Stage2_BrandAdvocacy
,s.Stage3_BrandAdvocacy
,s.Stage4_BrandAdvocacy
,s.Source_Filename
,s.DATE_ID
,s.SystemModStampKey
,s.SystemModStamp,
concat_ws("_",'$source',coalesce(e.country,a.country),s.ProdMetricsSrcId) AS ProdMetricsId,
concat_ws("_",'$source',coalesce(e.country,a.country),s.ExecPersonSrcId) AS ExecPersonId,
concat_ws("_",'$source',coalesce(e.country,a.country),s.ProductGroupSrcId) AS ProductGroupId,
coalesce(e.country,a.country) as Country,
t1.StartDate,
t1.EndDate,
s.BTR1,
s.BTR2,
s.BTR3,
t1.HashKey,
s.semanticHashKey,
NULL AS DQ,
NULL AS DQR,
current_timestamp() as ETLDate,
'$source' AS Source
FROM startEnd t1 
Left join stage_productmetrics s 
 ON t1.HashKey = s.HashKey
    AND t1.EndDate = s.DATE_ID
left join (Select  distinct PersonSrcId ,Country  from   $environment.sales_pharma_cockpit_gold.mart_Person where Source = '$source' and Country in $countries  ) e 
on s.ExecPersonSrcId = e.PersonSrcId  
left join (Select distinct ExecAccountSrcId ,Country from   $environment.sales_pharma_cockpit_gold.mart_Account_2 where Source = '$source' and Country in $countries ) a
on s.ExecPersonSrcId = a.ExecAccountSrcId
Where  coalesce(e.country,a.country) in  $countries 


;

create or replace temporary view merge_final as 
SELECT *
FROM
--some attributes are being updated twice in the same day, when this happens take latest version as truth for that day
(SELECT *, ROW_NUMBER() OVER (PARTITION BY ProdMetricsId,startDate ORDER BY LastModifiedDate DESC) AS RN
FROM merge_stage)
WHERE RN=1