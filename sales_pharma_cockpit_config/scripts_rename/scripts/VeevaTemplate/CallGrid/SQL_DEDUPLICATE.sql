CREATE OR REPLACE TEMP VIEW dedup_CallGrid AS
SELECT * FROM 
(SELECT
    Id as CallGridSrcID,
    OwnerId as SalesRepSrcId,
    IsDeleted as IsDeleted,
    Name as CallGridName,
    CurrencyIsoCode as CurrencyIsoCode,
    CreatedDate as CreatedDate,
    CreatedById as CreatedBySrcId,
    LastModifiedDate as LastModifiedDate,
    SystemModstamp as SystemModstamp,
    RB_P0011_AccountType__c as AccountType,
    RB_P0011_Parent_Record_Type__c as ParentRecordType,
    Coalesce(RB_P0111_APACSecondary_MedicalSpeciality__c,RB_P0119_EMEA_Secondary_Med_Speciality__c,RB_P0111_US_Secondary_Medical_Speciality__c,RB_P0111_Secondary_Medical_Specialty__c) as SecondaryMedicalSpeciality,
    Coalesce(RB_P0111_ASEANPrimary_Medical_Speciality__c,RB_P0119_EMEA_Primary_Med_Speciality__c,RB_P0111_US_Primary_Medical_Speciality__c,RB_P0111_Primary_Medical_Specialty__c) as PrimaryMedicalSpeciality,
    Coalesce(RB_P0111_ASEAN_Country__c,RB_P0119_EMEA_Country__c,RB_P0111_US_Country__c) as Country,
    RB_P0111_Department__c as Department,
    RB_P0111_Priority__c as Priority,
    RB_P0111_Product__c as ProductSrcId,
    RB_P0111_RecordType__c as RecordType,
    RB_P0111_Visit__c as Visit,
    Coalesce(RB_P_0111_Cycle_Team__c,RB_P0019_EMEA_Territory_Cycle_Team__c,RB_P0111_US_Territory_Cycle_Team__c) as CycleTeam,
    DATE_ID,
    Source_Filename,
    row_number() OVER (PARTITION BY Id, DATE_ID ORDER BY date_inserted ASC) as row_num
from LAND_CallGrid)
WHERE row_num = 1