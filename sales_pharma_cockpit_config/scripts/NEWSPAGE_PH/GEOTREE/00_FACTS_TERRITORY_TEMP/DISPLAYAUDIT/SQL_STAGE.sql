CREATE OR REPLACE TEMPORARY VIEW newspage_ph_fa_staging AS
SELECT
  CONCAT_WS('_', a.Source, a.CompanyCode, a.TxnKey, a.TxnCode) AS DisplayAuditId,
  CONCAT_WS('_', a.TxnKey, a.TxnCode) AS DisplayAuditSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.VisitKey) AS CallId,
  a.VisitKey AS CallSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.VisitCycleCode) AS CycleId,
  a.VisitCycleCode AS CycleSrcId,
  null as EndDate,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.PosCode) AS ExecAccountId,
  a.PosCode AS ExecAccountSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.TxnCode) AS ExecProductId,
  a.TxnCode AS ExecProductSrcId,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode) AS SalesRepId,
  a.SalesRepCode AS SalesRepSrcId,
  --CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode) as SalesTerritoryId,
  --a.SalesRepCode as SalesTerritorySrcId,
  CASE
    WHEN geo.NodeId IS NOT NULL THEN CONCAT(a.Source, '_', a.CompanyCode, '_', geo.NodeId)
    ELSE CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode)
  END AS SalesTerritoryId,  
  CASE
    WHEN geo.NodeId IS NOT NULL THEN geo.NodeId
    ELSE a.SalesRepCode
  END AS SalesTerritorySrcId,
  null as StartDate,
  CONCAT_WS('_', a.Source, a.CompanyCode, a.SalesRepCode) as UserTerritoryId,
  a.CompanyCode AS Country,
  a.Source,
  CONCAT(DATE_FORMAT(a.TimeIn, 'y'), DATE_FORMAT(a.TimeIn, 'LL'), DATE_FORMAT(a.TimeIn, 'dd')) AS ActivityDateKey,
  null as CLMPresentationId,
  null as CLMPresentationName,
  null as IsPrimaryDisplay,
  null as IsSecondaryDisplay,
  null as Location,
  CONCAT(a.LocName, ' (', a.LocCode, ')') AS Location_LOV,
  null as PDBrandBlock,
  null as PDEyeLevel,
  null as PDOptionalFieldA,
  null as PDShelfTray,
  null as PDWithinCategory,
  null as PictureTaken,
  null as ReasonDesc,
  null as SDCTU,
  null as SDFSDU,
  null as SDOptionalFieldA,
  null as SDOptionalFieldB,
  null as SDShelfHang,
  'ShareOfShelf' AS DisplayType,
  a.Value AS ShareOfShelf,  
  CASE
    WHEN a.IsCompetitor = 'C' THEN 1
    ELSE 0
  END AS IsCompetitor,
  a.FacingValueByCategory,
  a.TotalSizeOfShelf,    
  CURRENT_TIMESTAMP() AS ETLDate,
  false as IsDeleted,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(a.date_id, 4), '-', SUBSTRING(a.date_id, 5, 2), '-', RIGHT(a.date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(a.date_id, 4), '-', SUBSTRING(a.date_id, 5, 2), '-', RIGHT(a.date_id, 2)) AS DATE)) AS LastModifiedDate,
  a.SourceFile
FROM newspage_ph_fa_unique_audits a
LEFT JOIN dedup_PARTNERPOS_TERRITORY_MASTER geo ON a.CompanyCode = geo.CompanyCode AND a.PosCode = geo.POSCode;

CREATE OR REPLACE TEMPORARY VIEW newspage_ph_fa_product_stage AS 
  SELECT DISTINCT
    CONCAT_WS('_', Source, CompanyCode, TxnCode) AS ExecProductId,
    TxnCode AS ExecProductSrcId,
    NULL AS ParentId,
    NULL AS ProductId,
    NULL AS ManualMapId,
    NULL AS IntelligentMapId,
    NULL AS IntelligentMapLastUpd,
    CompanyCode AS Country,
    Source,
    SourceFile,
    FALSE AS IsDeleted,
    TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
    TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
    current_timestamp() AS ETLDate,
    NULL AS ExternalId1,
    NULL AS ExternalId2,
    null AS ExternalId3,
    NULL AS ExternalId4,    
    CASE
        WHEN IsCompetitor = 'C' THEN 1
        ELSE 0
    END AS ExternalId5,     
    NULL AS OnekeyId,
    Brand AS ProductDisplayName,
    null AS ProductRBCode,
    null AS EANCode,
    cast(NULL AS string) AS ProductTypeCode,
    'SOS' AS ProductTypeCode_LOV,
    NULL AS ProductTypeDesc,
    null AS UnitOfMeasure,
    CAST(NULL AS STRING) AS ProductStatus,
    1 AS ProductStatus_LOV,
    null as ProductGroup,
    NULL AS Brand,
    Brand AS Brand_LOV,
    NULL AS SubBrand,
    Brand AS SubBrand_LOV,
    NULL AS Sector,
    NULL AS CategoryGroup,
    NULL AS Category,
    NULL AS SubCategory,
    NULL AS SegmentGroup,
    NULL AS SegmentSubGroup,
    null AS Segment,
    NULL AS ConversionCases,
    NULL AS ConversionEaches
FROM newspage_ph_fa_unique_audits