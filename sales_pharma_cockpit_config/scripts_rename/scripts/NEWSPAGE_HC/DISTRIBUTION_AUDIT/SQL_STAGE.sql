CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_header_staging AS
SELECT	 
	CONCAT(DATE_FORMAT(TrxDate, 'y'), DATE_FORMAT(TrxDate, 'LL'), DATE_FORMAT(TrxDate, 'dd')) AS ActivityDateKey,
	CONCAT_WS('_', Source, CompanyCode, VisitKey) AS CallId,
	VisitKey AS CallSrcId,
	CONCAT_WS('_', Source, CompanyCode, PosCode) AS ExecAccountId,
	PosCode AS ExecAccountSrcId,
	TimeIn AS StartDate,
	TimeOut AS EndDate,
	CONCAT_WS('_', Source, CompanyCode, SalesRepCode) AS SalesRepId,
	SalesRepCode AS SalesRepSrcId,
	CONCAT_WS('_', Source, CompanyCode, NodeId) AS SalesTerritoryId,
	NodeId AS SalesTerritorySrcId,
	CONCAT_WS('_', Source, NodeId, SalesRepCode) AS UserTerritoryId,
	DATE_ID AS LastModifiedDate,
	CURRENT_TIMESTAMP() AS ETLDate,
	FALSE AS IsDeleted,
	Source,
	SourceFile
FROM newspage_hc_distributionaudit_header_visitkey_deduplicate;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_detail_staging AS
SELECT
  DistAuditId,
  DistAuditSrcId,
  CallSrcId,
  Country,
  Source,
  ExecProductId,
  ExecProductSrcId,
  ReasonDesc,
  InStock,
  IsMSL
FROM
  (SELECT    
      CONCAT_WS('_', dtl.Source, dtl.CompanyCode, hdr.VisitKey, dtl.PrdCode) AS DistAuditId, --final unique id on product level
      CONCAT_WS('_', hdr.VisitKey, dtl.PrdCode) AS DistAuditSrcId,
      hdr.VisitKey AS CallSrcId,
      dtl.CompanyCode AS Country,
      dtl.Source AS Source,
      CONCAT_WS('_', dtl.Source, dtl.CompanyCode, dtl.PrdCode) AS ExecProductId,
      dtl.PrdCode AS ExecProductSrcId,
      dtl.RsnCd AS ReasonDesc,
  -- 	SUM(CASE WHEN dtl.DistStatus='Y' THEN 1 ELSE 0 END) AS InStock,
  -- 	SUM(CASE WHEN dtl.Txt1='MSL' THEN 1 ELSE 0 END) AS IsMSL
      CASE WHEN dtl.DistStatus='Y' THEN 1 ELSE 0 END AS InStock,
      CASE WHEN dtl.IsMSL='MSL' THEN 1 ELSE 0 END AS IsMSL,
      hdr.TxnKey,
      ROW_NUMBER() OVER(PARTITION BY hdr.VisitKey, dtl.PrdCode ORDER BY regexp_extract(hdr.TxnKey, "[0-9]+", 0) DESC) TxnKey_rn
  FROM newspage_hc_distributionaudit_detail_deduplicate AS dtl
  INNER JOIN newspage_hc_distributionaudit_header_txnkey_deduplicate AS hdr ON dtl.TxnKey=hdr.TxnKey
  WHERE LEFT(dtl.TxnKey, 8) = 'DCPHAPHA') AS base
WHERE base.TxnKey_rn = 1
  -- GROUP BY DistAuditId, DistAuditSrcId, CallSrcId, Country, dtl.Source, ExecProductId, ExecProductSrcId, ReasonDesc;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_staging AS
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
	dtl.Country,
	dtl.Source,
	hdr.ActivityDateKey,
	NULL AS CreatedDate,
	NULL AS FacingsSimple,
	dtl.InStock,
	NULL AS IsAudited,
	dtl.IsMSL,
	NULL AS IsNPD,
	CASE WHEN IsMSL=1 AND InStock=1 THEN 1 ELSE 0 END AS MSLInStock,
	NULL AS MSLUnitsInStock,
	NULL AS NPDAvailOnShelf,
	NULL AS NPDDetailed,
	NULL AS NPDInStock,
	NULL AS NPDOrdered,
	NULL AS NPDUnitsInStock,
	NULL AS PictureTaken,
	dtl.ReasonDesc,
	NULL AS UnitsInStock,
	hdr.ETLDate,
	hdr.IsDeleted,
	hdr.LastModifiedDate,
	hdr.SourceFile
FROM newspage_hc_distributionaudit_header_staging AS hdr
INNER JOIN newspage_hc_distributionaudit_detail_staging AS dtl ON hdr.CallSrcId=dtl.CallSrcId