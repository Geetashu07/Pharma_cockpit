CREATE OR REPLACE TEMPORARY VIEW staging_newproductdevelopment AS
(
  SELECT
    CONCAT_WS('_', npd.source, npd.CompanyCode, npd.VisitKey, npd.PrdCode, npd.POSCode) AS NPDId,
    CONCAT_WS('_', npd.CompanyCode, npd.VisitKey, npd.PrdCode, npd.POSCode) AS NPDSrcId,
    CONCAT_WS('_', 'Newspage_PH', npd.CompanyCode, npd.POSCode) AS ExecAccountId,
    npd.POSCode AS ExecAccountSrcId,
    CONCAT_WS('_', npd.source, npd.CompanyCode, npd.PrdCode) AS ExecProductId,
    npd.PrdCode AS ExecProductSrcId,
    CONCAT_WS('_', npd.source, npd.CompanyCode, npd.VisitKey) AS CallId,
    npd.VisitKey AS CallSrcId,
    CONCAT_WS('_', npd.source, npd.CompanyCode, npd.VisitCycleCode) AS CycleId, -- No use
    npd.VisitCycleCode AS CycleSrcId, -- Null
    CONCAT_WS('_', npd.source, npd.CompanyCode, npd.SalesRepCode) AS SalesRepId,
    npd.SalesRepCode AS SalesRepSrcId,
    IF(
      partnerpos.NodeId IS NOT NULL,
      CONCAT(npd.Source, '_', npd.CompanyCode, '_', partnerpos.NodeId),
      CONCAT_WS('_', npd.Source, npd.CompanyCode, npd.SalesRepCode)
    ) AS SalesTerritoryId,
    IF(
      partnerpos.NodeId IS NOT NULL,
      partnerpos.NodeId,
      npd.SalesRepCode
    ) AS SalesTerritorySrcId,
    CAST(DATE_FORMAT(TrxDate, 'yyyyMMdd') AS INT) AS CallDateKey,
    IF(npd.IsSKUDetailed = 'Y', 1, 0) AS NPDDetailed,
    IF(npd.IsSKUOrdered = 'Y', 1, 0) AS NPDOrdered,
    IF(npd.IsSKUVisible = 'Y', 1, 0) AS NPDAvailOnShelf,
    npd.source AS Source,
    npd.CompanyCode AS Country,
    npd.Source_Filename,
    CURRENT_TIMESTAMP() AS LastModifiedDate, -- current_timestamp
    CURRENT_TIMESTAMP() AS CreatedDate, -- current_timestamp, don't update in merge
    CURRENT_TIMESTAMP() AS ETLDate,
    NULL AS DQ,
    NULL AS DQR
  FROM
    dedup_newproductdevelopment npd
  LEFT JOIN 
    dedup_PARTNERPOS_TERRITORY_MASTER partnerpos ON partnerpos.CompanyCode = npd.CompanyCode AND partnerpos.PosCode = npd.POSCode
);