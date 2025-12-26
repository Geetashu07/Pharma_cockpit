create or replace temporary view dedup_veeva_kpi_report_data AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as VeevaKPIReportDataSrcId,
RB_Country_Code__c as Country,
Source_Filename as SourceFile,
IsDeleted as IsDeleted,
CreatedDate as CreatedDate,
LastModifiedDate as LastModifiedDate,
RB_Year__c as Year,
RB_Segmentation__c as Segmentation_LOV,
RB_Cycle_Start_Date__c as StartDate,
RB_Cycle_End_Date__c as EndDate,
RB_Cycle__c as CycleName,
RB_Targetted_Calls__c as TargettedCalls,
RB_Actual_Calls__c as ActualCalls,
RB_Frequency_Target__c as FrequencyTarget,
RB_Frequency_Actual__c as FrequencyActual,
RB_Reach_Target__c as ReachTarget,
RB_Reach_Actual__c as ReachActual,
RB_Line_of_Business__c as LineOfBusiness
FROM LAND_Veeva_KPI_Report_Data
) as x 

WHERE ROWNUM =1 