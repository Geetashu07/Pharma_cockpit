create or replace temporary view dedup_salesterritory AS
SELECT 
SalesTerritorySrcId,
TerritoryName,
ParentTerritoryId,
Description,
ExternalId,
LastModifiedDate,
LastModifiedById,
Country,
SystemModstamp,
DATE_ID,
SourceFile
FROM (
SELECT
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
    TerritoryName,
    TRIM(REPLACE(REPLACE(UPPER(ParentTerritoryId),char(10),''),char(13),'')) as ParentTerritoryId,
    NULL as Description,
    ExternalId,
    LastModifiedDate,
    NULl as LastModifiedById,
    NULL as SystemModstamp,
    Country,
    SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as DATE_ID,
    Source_Filename AS SourceFile,
    ROW_NUMBER() OVER (PARTITION BY TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')),  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) 
                       ORDER BY  SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) DESC) AS rowNum
--land table is paramaterised so this etl process can be done with old incremetal arhive
--and new daily snapshort archive
FROM LAND_SalesTerritory) 
where rowNum = 1
AND lastModifiedDate IS NOT NULL