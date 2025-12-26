CREATE OR REPLACE TEMPORARY VIEW newspage_hc_visionstore_extract AS
SELECT 
  CompanyCode,
  PartnerCode,
  PartnerName,
  SalesRepCode,
  SalesRepName,
  SalesRepType,
  POSCode,
  POSName,
  VSScoreCode,
  VSScoreDesc,
  VSType,
  TrxNo,
  LineCD,
  SeqNo,
  Category,
  Brand,
  VSKPI,
  VSScore,
  MSLInd,
  Measurement,
  TargetKPI,
  TargetOperand,
  OwnPrd,
  CompPrd,
  VSStartYear,
  VSStartMth,
  VSEndYear,
  VSEndMth,
  Status,
  Version,
  VisitCycleCode,
  VisitDate,
  TargetScore,
  AchievedScore,
  AchievedPercentage,
  VSYear,
  VSMonth,
  VSWeek,
  VSQuarter,
  VSCode,
  Txt1,
  Txt2,
  Txt3,
  Txt4,
  Txt5,
  -- Txt6, --not present in the historical files before 2021; value not used in SQL_STAGE.sql;  
  Decimal1,
  Decimal2,
  Decimal3,
  Decimal4,
  CallSrcId,
  '$source' AS Source,
  source_filename AS SourceFile,
  date_id_calc AS DATE_ID
FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB02_VS)
WHERE AchievedScore IS NOT NULL;


CREATE OR REPLACE TEMPORARY VIEW newspage_hc_visionstore_extract_id AS
SELECT
  CONCAT_WS('_', Source, CompanyCode, TrxNo, LineCD) AS AuditId,
  CONCAT_WS('_', TrxNo, LineCD) AS AuditSrcId,
  *
FROM newspage_hc_visionstore_extract;


CREATE OR REPLACE TEMPORARY VIEW newspage_hc_visionstore_deduplicate AS
SELECT * FROM (
  SELECT
    ROW_NUMBER() OVER (PARTITION BY (AuditId) ORDER BY (DATE_ID) DESC) AS ROWNUM,
	*
  FROM newspage_hc_visionstore_extract_id
) q
 WHERE ROWNUM = 1;