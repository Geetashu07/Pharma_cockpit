create or replace temporary view dedup_distributor AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (RB_Wholesaler_Account__c) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename AS SourceFile,
RB_Wholesaler_Account__c AS DistributorSrcId
FROM LAND_distributor
) as x

WHERE ROWNUM =1