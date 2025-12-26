CREATE OR REPLACE TEMPORARY VIEW visit_data AS
SELECT DISTINCT
  CONCAT(DATE_FORMAT(a.TimeIn, 'y'), DATE_FORMAT(a.TimeIn, 'LL'), DATE_FORMAT(a.TimeIn, 'dd')) AS ActivityDateKey,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.VisitKey) AS CallId,
  a.VisitKey AS CallSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.PosCode) AS ExecAccountId,
  a.PosCode AS ExecAccountSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode) AS SalesRepId,
  a.SalesRepCode AS SalesRepSrcId,
  a.TimeIn AS StartDate,
  a.TimeOut AS EndDate,
  --CONCAT_WS('_', Source, CompanyCode, SalesRepCode) AS SalesTerritoryId,
  --SalesRepCode AS SalesTerritorySrcId,
  CASE
    WHEN geo.NodeId IS NOT NULL THEN CONCAT(a.Source, '_', a.CompanyCode, '_', geo.NodeId)
    ELSE CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode)
  END AS SalesTerritoryId,  
  CASE
    WHEN geo.NodeId IS NOT NULL THEN geo.NodeId
    ELSE a.SalesRepCode
  END AS SalesTerritorySrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode) AS UserTerritoryId,
  a.SalesRepCode AS UserTerritorySrcId,
  FALSE AS IsDeleted,
  a.CompanyCode AS Country,
  a.Source
FROM newspage_ph_distributionaudit_unique_audits a
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON a.CompanyCode = geo.CompanyCode AND a.PosCode = geo.POSCode;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_detail_staging AS
SELECT
  DistAuditId,
  DistAuditSrcId,
  ExecProductId,
  ExecProductSrcId,
  CallSrcId,
  ReasonDesc,
  LocationName_LOV,
  Country,
  InStock,
  IsMSL,
  MSLType,
  FacingsSimple,
  IsOrdered,
  IsAudited,
  LastModifiedDate,
  CreatedDate,
  ETLDate,
  SourceFile
FROM (
  SELECT
    CONCAT_WS('_', Source, CompanyCode, VisitKey, PrdCode, LocCode) AS DistAuditId,
    CONCAT_WS('_', VisitKey, PrdCode, LocCode) AS DistAuditSrcId,
    CONCAT_WS('_', Source, CompanyCode, PrdCode) AS ExecProductId,
    PrdCode AS ExecProductSrcId,
    VisitKey AS CallSrcId,
    RsnCd AS ReasonDesc,
    LocName AS LocationName_LOV,
    CASE WHEN DistStatus = 'Y' THEN 1 ELSE 0 END AS InStock,
    CASE WHEN InVisibility = 'Y' THEN 1 ELSE 0 END AS FacingsSimple,
    CASE WHEN InSales = 'Y' THEN 1 ELSE 0 END AS IsOrdered,
    CASE WHEN IsMSL = 'Y' THEN 1 ELSE 0 END AS IsMSL,
    MSLType,
    1 AS IsAudited,
    CompanyCode AS Country,
    TxnKey,
    SourceFile,
    TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
    TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    ROW_NUMBER() OVER(PARTITION BY CompanyCode, VisitKey, PrdCode ORDER BY regexp_extract(TxnKey, "[0-9]+", 0) DESC) TxnKey_rn
  FROM newspage_ph_distributionaudit_unique_audits) AS base
WHERE base.TxnKey_rn = 1;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_distributionaudit_staging AS
SELECT 
  dtl.DistAuditId,
  dtl.DistAuditSrcId,
  hdr.ExecAccountId,
  hdr.ExecAccountSrcId,
  hdr.CallId,
  hdr.CallSrcId,
  hdr.EndDate,
  dtl.ExecProductId,
  dtl.ExecProductSrcId,
  hdr.SalesRepId,
  hdr.SalesRepSrcId,
  hdr.SalesTerritoryId,
  hdr.SalesTerritorySrcId,
  hdr.StartDate,
  hdr.UserTerritoryId,
  hdr.Country,
  hdr.Source,
  hdr.ActivityDateKey,
  dtl.CreatedDate,
  dtl.FacingsSimple,
  dtl.InStock,
  dtl.IsAudited,
  dtl.IsMSL,
  dtl.MSLType,
  NULL AS IsNPD,
  CASE WHEN dtl.IsMSL = 1 AND dtl.InStock = 1 THEN 1 ELSE 0 END AS MSLInStock,
  NULL AS MSLUnitsInStock,
  NULL AS NPDAvailOnShelf,
  NULL AS NPDDetailed,
  NULL AS NPDInStock,
  NULL AS NPDOrdered,
  NULL AS NPDUnitsInStock,
  NULL AS PictureTaken,
  dtl.ReasonDesc,
  NULL AS UnitsInStock,
  dtl.IsOrdered,
  NULL AS LocationName,
  dtl.LocationName_LOV,
  dtl.ETLDate,
  hdr.IsDeleted,
  dtl.LastModifiedDate,
  dtl.SourceFile
FROM visit_data AS hdr
INNER JOIN newspage_ph_distributionaudit_detail_staging AS dtl ON hdr.CallSrcId=dtl.CallSrcId AND hdr.Country = dtl.Country