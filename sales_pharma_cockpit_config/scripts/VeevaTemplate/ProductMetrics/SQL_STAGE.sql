create or replace temporary view staging_productmetrics as   
select * from ( 
select   
ProdMetricsSrcId,
IsDeleted,
Name,
CurrencyIsoCode,
CreatedDate,
CreatedById,
LastModifiedDate,
LastModifiedById,
ExecPersonSrcId,
Awareness,
Selling_Stage,
Formulary_Status,
Movement,
ProductGroupSrcId,
Segment,
Speaker_Skills,
Investigator_Readiness,
Engagements,
External_ID,
Decile,
Adoption_Level,
Detail_Group,
Clinical_Trials_Expertise,
Investigator_smb,
Formulary_Inclusion_Steps,
Potential,
Location,
RB_Account_Segmentation,
RB_Brand_Advocacy,
Stage1_BrandAdvocacy,
Stage2_BrandAdvocacy,
Stage3_BrandAdvocacy,
Stage4_BrandAdvocacy,
Source_Filename,
NULL AS DQ,
NULL AS DQR,
current_timestamp() as ETLDate,
cast("Veeva" as STRING) AS Source,
SystemModStampKey,
row_number() over(partition by ProdMetricsSrcId, SystemModStampKey order by SystemModStamp desc) as rnd
FROM dedup_productmetrics ) as y 
where rnd =1
;

create or replace temporary view staging as
Select s.*,
concat('Veeva_',coalesce(e.country,a.country),'_',s.ProdMetricsSrcId) AS ProdMetricsId,
concat('Veeva_',coalesce(e.country,a.country),'_',s.ExecPersonSrcId) AS ExecPersonId,
concat('Veeva_',coalesce(e.country,a.country),'_',s.ProductGroupSrcId) AS ProductGroupId,
coalesce(e.country,a.country) as Country
from staging_productmetrics as s 
left join $environment.sales_pharma_cockpit_gold.mart_person as e 
on s.ExecPersonSrcId = e.PersonSrcId and e.Source = "Veeva" and e.Country in $countries
left join $environment.sales_pharma_cockpit_gold.mart_Account as a
on s.ExecPersonSrcId = a.ExecAccountSrcId and a.Source = "Veeva" and a.Country in $countries