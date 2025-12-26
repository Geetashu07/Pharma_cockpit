CREATE OR REPLACE TEMPORARY VIEW staging_distributor AS    
SELECT
  CompanyCode As Country,
  Source,
  CONCAT(Source, '_', CompanyCode, '_', CustomerCode) AS DistributorId,
  CustomerCode As DistributorSrcId,
  CustomerDesc As DistributorName,
  CustomerCode As DistributorCode,
  IF(CustomerStatus == 1, 'false', 'true') AS IsActive,
  IsDeleted,
  Source_Filename,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS CreatedDate,
  TO_TIMESTAMP(CAST(CONCAT(LEFT(date_id, 4), '-', SUBSTRING(date_id, 5, 2), '-', RIGHT(date_id, 2)) AS DATE)) AS LastModifiedDate,
  CURRENT_TIMESTAMP() AS ETLDate
FROM dedup_RB01_CUSTOMER;

CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT * FROM staging_distributor