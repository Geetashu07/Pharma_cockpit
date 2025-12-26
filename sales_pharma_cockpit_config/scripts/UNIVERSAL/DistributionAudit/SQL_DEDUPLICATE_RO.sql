CREATE OR REPLACE TEMPORARY VIEW DEDUP_DistributionAudit AS
SELECT
  *
FROM
  (
    SELECT
      ROW_NUMBER() OVER (
          PARTITION BY
            (TRIM(REPLACE(REPLACE(UPPER(DistAuditSrcId), CHAR(10), ''), CHAR(13), '')), Country)
          ORDER BY
            COALESCE(
              DATE_FORMAT(CAST(LastModifiedDate AS TIMESTAMP), 'yyyyMMdd'),
              SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id') + 8, 8)
            ) DESC
        ) AS rowNum,
      TRIM(REPLACE(REPLACE(UPPER(DistAuditSrcId), CHAR(10), ''), CHAR(13), '')) AS DistAuditSrcId,
      TRIM(REPLACE(REPLACE(UPPER(CallSrcId), CHAR(10), ''), CHAR(13), '')) AS CallSrcId,
      TRIM(
        REPLACE(REPLACE(UPPER(ExecAccountSrcId), CHAR(10), ''), CHAR(13), '')
      ) AS ExecAccountSrcId,
      TRIM(
        REPLACE(REPLACE(UPPER(ExecProductSrcId), CHAR(10), ''), CHAR(13), '')
      ) AS ExecProductSrcId,
      TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId), CHAR(10), ''), CHAR(13), '')) AS SalesRepSrcId,
      TRIM(
        REPLACE(REPLACE(UPPER(SalesTerritorySrcId), CHAR(10), ''), CHAR(13), '')
      ) AS SalesTerritorySrcId,
      ActivityDateKey,
      Country,
      CreatedDate,
      ActualSOS,
      InStock,
      IsAudited,
      IsDeleted,
      IsMSL,
      IsNPD,
      LastModifiedDate,
      SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id') + 8, 8) AS date_id,
      MSLInStock,
      CAST(NULL AS INT) AS MSLUnitsInStock,
      NPDAvailOnShelf,
      NPDDetailed,
      NPDInStock,
      NPDOrdered,
      NPDUnitsInStock,
      PictureTaken,
      ReasonDesc,
      Source_Filename AS SourceFile,
      -- TargetShelfLevel,
      UnitsInStock,
      FacingsSimple,
      'Universal' AS Source,
      CURRENT_TIMESTAMP() AS ETLDate
    FROM
      land_DistributionAudit
  )
WHERE
  rowNum = 1;