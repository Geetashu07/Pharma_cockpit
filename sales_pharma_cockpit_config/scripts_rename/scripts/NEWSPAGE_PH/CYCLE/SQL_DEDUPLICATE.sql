CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_CYCLEPLAN AS
SELECT * FROM (
SELECT *, row_number() OVER (PARTITION BY PartnerCode,PartnerName,CyclePlanDesc,CyclePlanCd,CompanyCode  ORDER BY date_id DESC, date_id_time DESC) as rn 
  FROM (
select CompanyCode
       , PartnerCode
       , PartnerName
       , CyclePlanCd
       , CyclePlanDesc
       , StartDate
       , EndDate
       , IsLinkSurvey
       , IsLinkMSL
       , source_filename
       , SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
       , RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time
  FROM LAND_RB01_CYCLEPLAN)
)   
where rn = 1;