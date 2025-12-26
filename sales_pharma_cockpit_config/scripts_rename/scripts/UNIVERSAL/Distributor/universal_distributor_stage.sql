CREATE OR REPLACE TEMPORARY VIEW staging_distributor AS    
SELECT
CONCAT('Universal_', Country, '_', UPPER(DistributorId)) AS DistributorId
, UPPER(DistributorId) AS DistributorSrcId 
, CreatedDate
, DistributorCode
, DistributorName
, IsDeleted
, LastModifiedDate
, IsActive AS STATUS
, Country
, CURRENT_TIMESTAMP() AS ETLDate
, CAST("Universal" AS STRING) AS Source
, Source_Filename
FROM dedup_distributor;

CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT * FROM staging_distributor