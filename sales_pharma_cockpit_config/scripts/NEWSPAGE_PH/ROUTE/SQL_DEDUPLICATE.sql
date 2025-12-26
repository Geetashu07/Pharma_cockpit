CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_VISITPLAN AS
SELECT * 
FROM (
  SELECT
    CompanyCode,
    '$source' As Source,
    PartnerCode,
    SalesRepCode,
    CustomerCode,
    VisitKey,
    VisitDate,
    VisitCycleCode,
    VisitCycleDesc,
    VisitCycleType,
    IF(VisitConfirmationStatus='Y',1,0 ) AS VisitConfirmationStatus,
    ScheduleStartTime,
    ScheduleEndTime,
    OperationFlag,
    source_filename,
    date_id_calc AS date_id,
    ROW_NUMBER() OVER (PARTITION BY (CompanyCode, VisitKey, PartnerCode, SalesRepCode, CustomerCode, VisitDate, VisitCycleCode, VisitCycleType, ScheduleStartTime, ScheduleEndTime, OperationFlag) ORDER BY date_id_calc DESC, date_id_time DESC) as ROWNUM
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB01_VISITPLAN)) AS src
WHERE ROWNUM = 1;