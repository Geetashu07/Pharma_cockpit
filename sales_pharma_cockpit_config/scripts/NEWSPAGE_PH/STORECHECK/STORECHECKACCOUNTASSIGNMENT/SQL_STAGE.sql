CREATE OR REPLACE TEMPORARY VIEW STAGE_STORECHECKACCOUNTASSIGNMENT AS
(
  SELECT
    CONCAT_WS('_', Source, CompanyCode, POSCode) AS ExecAccountId,
    POSCode AS ExecAccountSrcId,
    CONCAT_WS('_', Source, CompanyCode, StoreCheckCode) AS StoreCheckId,
    StoreCheckCode AS StoreCheckSrcId,
    CompanyCode AS Country,
    Source,
    CAST(StartDate AS DATE) AS StartDate,
    CAST(EndDate AS DATE) AS EndDate,
    StoreCheckDesc,
    Status,
    Location AS LocationCode,
    SourceFile,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    CURRENT_TIMESTAMP() AS CreatedDate
  FROM
    DEDUP_RB01_STKCHCK_CUST_ASSIGNMENT
);

CREATE OR REPLACE TEMPORARY VIEW STAGE_STORECHECK AS
(
  SELECT
    *,
    CURRENT_TIMESTAMP() AS LastModifiedDate,
    CURRENT_TIMESTAMP() AS ETLDate,
    CURRENT_TIMESTAMP() AS CreatedDate
  FROM
    (
      SELECT
        CONCAT_WS('_', Source, CompanyCode, StoreCheckCode) AS StoreCheckId,
        StoreCheckCode AS StoreCheckSrcId,
        CompanyCode AS Country,
        Source,
        CAST(StartDate AS DATE) AS StartDate,
        CAST(EndDate AS DATE) AS EndDate,
        StoreCheckDesc,
        Status,
        SourceFile,
        ROW_NUMBER() OVER (
            PARTITION BY StoreCheckCode, CompanyCode
            ORDER BY date_id DESC, date_id_time desc
          ) AS rn
      FROM
        DEDUP_RB01_STKCHCK_CUST_ASSIGNMENT
    )
  WHERE
    rn = 1
)