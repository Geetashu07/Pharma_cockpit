CREATE OR REPLACE TEMPORARY VIEW staging_pointofsalesmaterial AS
(
  SELECT
    CONCAT_WS(
      '_', source, CompanyCode, VisitKey, POSMCode, BrandCode, SegmentCode, POSCode
    ) AS POSMId,
    CONCAT_WS('_', CompanyCode, VisitKey, POSMCode, BrandCode, SegmentCode, POSCode) AS POSMSrcId,
    CONCAT_WS('_', source, CompanyCode, VisitKey) AS CallId,
    VisitKey AS CallSrcId,
    IF(VisitCycleCode IS NOT NULL, CONCAT_WS('_', source, CompanyCode, VisitCycleCode), NULL) AS CycleId, -- VisitCycleCode is always NULL
    VisitCycleCode AS CycleSrcId, -- Null
    CONCAT_WS('_', 'Newspage_PH', CompanyCode, POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    CONCAT_WS('_', source, CompanyCode, SalesRepCode) AS SalesRepId,
    SalesRepCode AS SalesRepSrcId,
    IF(NodeID IS NOT NULL, CONCAT_WS('_', source, CompanyCode, NodeID), NULL) AS SalesTerritoryId, -- NodeID is always NULL
    NodeId AS SalesTerritorySrcId, -- Null
    CAST(DATE_FORMAT(TrxDate, 'yyyyMMdd') AS INT) AS CallDateKey,
    CAST(TimeIn AS TIMESTAMP) AS CallStartTime,
    CAST(TimeOut AS TIMESTAMP) AS CallEndTime,
    POSMCode,
    POSMDesc AS POSMName,
    BrandCode,
    BrandDesc AS BrandPOSM,
    SegmentCode,
    SegmentDesc AS Segment,
    LocCode AS LocationCode,
    LocName AS LocationName,
    CAST(AmtSited AS SMALLINT) AS POSMQuantity,
    source AS Source,
    CompanyCode AS Country,
    Source_Filename,
    CURRENT_TIMESTAMP() AS LastModifiedDate, -- current_timestamp
    CURRENT_TIMESTAMP() AS CreatedDate, -- current_timestamp, don't update in merge
    CURRENT_TIMESTAMP() AS ETLDate,
    NULL AS DQ,
    NULL AS DQR
  FROM
    dedup_pointofsalesmaterial
);