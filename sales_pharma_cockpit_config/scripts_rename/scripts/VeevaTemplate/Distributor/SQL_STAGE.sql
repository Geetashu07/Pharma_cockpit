create or replace temporary view staging_distributor as    
select
current_timestamp() AS ETLDate,
cast("Veeva" AS STRING) AS Source,
SourceFile,
DistributorSrcId
FROM dedup_distributor

