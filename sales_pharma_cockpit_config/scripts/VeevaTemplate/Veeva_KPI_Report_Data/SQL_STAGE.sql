create or replace temporary view staging_veeva_kpi_report_data as    
select   


concat('Veeva_',Country, '_',VeevaKPIReportDataSrcId) as Veeva_KPI_Report_DataId,
cast("Veeva" as STRING) as Source,
current_timestamp as ETLDate,
VeevaKPIReportDataSrcId,
Country,
SourceFile,
IsDeleted,
CreatedDate,
LastModifiedDate,
cast(replace(Year,",","") as integer) as Year,
Segmentation_LOV,
StartDate,
EndDate,
CycleName,
cast(TargettedCalls as double) as TargettedCalls,
cast(ActualCalls as double)  as ActualCalls,
cast(FrequencyTarget as double)  as FrequencyTarget,
cast(FrequencyActual as double)  as FrequencyActual,
cast(ReachTarget as double)  as ReachTarget,
cast(ReachActual as double)  as ReachActual,
LineOfBusiness,
case when LineOfBusiness = 'HCP' then 'Medical' else LineOfBusiness end as Channel_LOV,
cast( null as string) as Channel,
cast(null as integer) as DQ,
cast(null as array<string>) as DQR,
cast(null as string) as Segmentation

FROM dedup_veeva_kpi_report_data
where Country in $countries