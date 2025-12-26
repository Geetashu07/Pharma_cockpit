CREATE OR REPLACE TEMPORARY VIEW STAGING_DistributionAudit AS
SELECT
  CONCAT_WS('_', Source, Country, DistAuditSrcId) AS DistAuditId,
  DistAuditSrcId,
  CONCAT_WS('_', Source, Country, CallSrcId) AS CallId,
  CallSrcId,
  CONCAT_WS('_', Source, Country, ExecAccountSrcId) AS ExecAccountId,
  ExecAccountSrcId,
  CONCAT_WS('_', Source, Country, ExecProductSrcId) AS ExecProductId,
  ExecProductSrcId,
  CONCAT_WS('_', Source, Country, SalesRepSrcId) AS SalesRepId,
  SalesRepSrcId,
  CONCAT_WS('_', Source, Country, SalesTerritorySrcId) AS SalesTerritoryId,
  SalesTerritorySrcId,
  TRY_CAST(
    DATE_FORMAT(
      COALESCE(
        CAST(ActivityDateKey AS TIMESTAMP),
        TO_TIMESTAMP(CAST(ActivityDateKey AS STRING), 'yyyyMMdd')
      ),
      'yyyyMMdd'
    ) AS INT
  ) AS ActivityDateKey,
  ActualSOS,
  Country,
  CreatedDate,
  InStock,
  IsAudited,
  IsDeleted,
  IsMSL,
  IsNPD,
  LastModifiedDate,
  MSLInStock,
  MSLUnitsInStock,
  NPDAvailOnShelf,
  NPDDetailed,
  NPDInStock,
  NPDOrdered,
  NPDUnitsInStock,
  PictureTaken,
  ReasonDesc,
  SourceFile,
  -- TargetShelfLevel,
  UnitsInStock,
  FacingsSimple,
  Source,
  COALESCE(DATE_FORMAT(CAST(LastModifiedDate AS TIMESTAMP), 'yyyyMMdd'), date_id) AS DATE_ID,
  ETLDate
FROM
  DEDUP_DistributionAudit;