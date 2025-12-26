create or replace temporary view dedup_salesterritory AS
SELECT 
SalesTerritorySrcId,
TerritoryName,
ParentTerritoryId,
Description,
ExternalId,
Country,
TerritoryCycleTeam,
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
    RB_P0090_Country_Code__c AS Country,
    RB_P0105_Territory_Cycle_Team__c AS TerritoryCycleTeam,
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