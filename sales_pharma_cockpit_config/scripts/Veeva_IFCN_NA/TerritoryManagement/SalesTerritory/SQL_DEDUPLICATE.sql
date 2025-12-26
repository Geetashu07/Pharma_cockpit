--in ifcn data there are multiple options for all id's, check which is right
create or replace temporary view dedup_salesterritory AS
SELECT 
SalesTerritorySrcId,
TerritoryName,
ParentTerritoryId,
Description,
ExternalId,
LastModifiedDate,
LastModifiedById,
SystemModstamp,
DATE_ID,
SourceFile
FROM (
SELECT
    Id AS SalesTerritorySrcId,
    Name AS TerritoryName,
    ParentTerritory2Id AS ParentTerritoryId,
    Description,
    NULL AS ExternalId, --review this colum
    LastModifiedDate,
    LastModifiedById,
    SystemModstamp,
    DATE_ID,
    Source_Filename AS SourceFile,
    row_number() OVER (PARTITION by Id, DATE_ID ORDER BY date_inserted ASC ) as row_num
    
--land table is paramaterised so this etl process can be done with old incremetal arhive
--and new daily snapshort archive
FROM $land_table ) 
where row_num = 1