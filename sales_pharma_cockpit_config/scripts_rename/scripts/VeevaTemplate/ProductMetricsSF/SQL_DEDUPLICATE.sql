CREATE OR REPLACE TEMP VIEW dedup_productmetrics AS
SELECT
*
FROM (
    SELECT
Id AS ProdMetricsSrcId,
IsDeleted AS IsDeleted,
Name AS Name,
CurrencyIsoCode AS CurrencyIsoCode,
CreatedDate AS CreatedDate,
CreatedById AS CreatedById,
LastModifiedDate AS LastModifiedDate,
LastModifiedById AS LastModifiedById,
Account_vod__c AS ExecPersonSrcId,
Awareness__c AS Awareness,
Selling_Stage__c AS Selling_Stage,
Formulary_Status_QS__c AS Formulary_Status,
Movement__c AS Movement,
Products_vod__c AS ProductGroupSrcId,
Segment__c AS Segment,
Speaker_Skills__c AS Speaker_Skills,
Investigator_Readiness__c AS Investigator_Readiness,
Engagements__c AS Engagements,
External_ID_vod__c AS External_ID,
Decile__c AS Decile,
Adoption_Level__c AS Adoption_Level,
Detail_Group_vod__c AS Detail_Group,
Clinical_Trials_Expertise_QS__c AS Clinical_Trials_Expertise,
Investigator_smb__c AS Investigator_smb,
Formulary_Inclusion_Steps_QS__c AS Formulary_Inclusion_Steps,
Potential_QS__c AS Potential,
Location_vod__c AS Location,
RB_Account_Segmentation__c AS BrandPotential,
RB_Brand_Advocacy__c AS RB_Brand_Advocacy,
RB_Stage_1_Brand_Advocacy__c AS Stage1_BrandAdvocacy,
RB_Stage_2_Brand_Advocacy__c AS Stage2_BrandAdvocacy,
RB_Stage_3_Brand_Advocacy__c AS Stage3_BrandAdvocacy,
RB_Stage_4_Brand_Advocacy__c AS Stage4_BrandAdvocacy,
RB_Stage_1_BTR__c AS BTR1,
RB_Stage_2_BTR__c AS BTR2,
RB_Stage_3_BTR__c AS BTR3,
Source_Filename AS Source_Filename,
DATE_ID,
date_format(cast(SystemModStamp as timestamp),'yyyyMMdd') as SystemModStampKey,
cast(SystemModStamp as timestamp) as SystemModStamp,
ROW_NUMBER() OVER (PARTITION BY  Id, DATE_ID ORDER BY date_inserted ASC ) as row_num
FROM $land_table
    )
WHERE row_num=1 




