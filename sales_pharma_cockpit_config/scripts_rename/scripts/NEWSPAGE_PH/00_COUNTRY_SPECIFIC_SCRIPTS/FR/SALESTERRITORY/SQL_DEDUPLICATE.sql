CREATE OR REPLACE TEMPORARY VIEW dedup_UNIVERSAL_AccountTerritory
AS
SELECT 
--   sha1(CONCAT_WS('_', AccountTerritorySrcId, ExecAccountSrcId, SalesTerritorySrcId, IsDeleted, Country, ExternalId1, Name, DateModification)) AS hashKey,
--   sha1(CONCAT_WS('_', AccountTerritorySrcId, ExecAccountSrcId, SalesTerritorySrcId, IsDeleted, Country, ExternalId1, Name, DateModification)) AS SemanticHashKey,
  concat('$source','_',country,'_', SalesTerritorySrcId) as SalesTerritoryId,
  SalesTerritorySrcId,
  concat('$source','_',country,'_', BrickSrcId) as BrickId,
  BrickSrcId,
  date_id,
  Country,
  IsDeleted, 
  LastModifiedDate,
  DateModification,
  Name,
  Source_Filename,
  DQ,
  DQR
 FROM 
(
    SELECT 
    ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(SPLIT(AccountTerritorySrcId, '_')[1]),char(10),''),char(13),'')), Country, ExternalId1, TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')), IsDeleted, Name) ORDER BY SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) DESC, RTRIM('.txt',RIGHT(Source_Filename, 10)) DESC) AS rowNum,    
    TRIM(REPLACE(REPLACE(UPPER(SPLIT(AccountTerritorySrcId, '_')[1]),char(10),''),char(13),'')) as AccountTerritorySrcId, 
    TRIM(REPLACE(REPLACE(UPPER(SPLIT(ExecAccountSrcId, '_')[1]),char(10),''),char(13),'')) as ExecAccountSrcId,
    TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
    TRIM(REPLACE(REPLACE(UPPER(ExternalId1),char(10),''),char(13),'')) as BrickSrcId,
    SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
    Country,
    IsDeleted, 
    LastModifiedDate,    
    DateModification,
    ExternalId1,
    Name,
    SourceFile AS EmptySourceFileToSkip, -- nulls
    LastModifiedById, -- nulls
    CreatedDate, -- nulls
    LastViewedDate, -- nulls
    LastReferencedDate, -- nulls
    MobileId, -- nulls
    Source_Filename,
    NULL as DQ,
    NULL as DQR
  FROM  LAND_UNIVERSAL_AccountTerritory
  WHERE SalesTerritorySrcId IS NOT NULL AND ExternalId1 IS NOT NULL)
WHERE rowNum = 1;

CREATE OR REPLACE TEMPORARY VIEW dedup_UNIVERSAL_Brick_Child
AS
SELECT *
FROM (
    SELECT
    sha1(CONCAT_WS('_', SalesTerritorySrcId, Country, BrickSrcId, Name, DateModification)) AS hashKey,
    sha1(CONCAT_WS('_', SalesTerritorySrcId, Country, BrickSrcId, Name, DateModification)) AS SemanticHashKey,
    concat('$source','_',country,'_', BrickSrcId) AS SalesTerritoryId,
    BrickSrcId AS SalesTerritorySrcId,
    concat('$source','_',country,'_', SalesTerritorySrcId) AS ParentTerritoryId,
    SalesTerritorySrcId AS ParentTerritorySrcId,
    date_id,
    Country,
    IsDeleted, 
    LastModifiedDate,
    DateModification,
    Name AS TerritoryName,
    0 AS isParent,
    Source_Filename,
    DQ,
    DQR,
    ROW_NUMBER() OVER (PARTITION BY Country, BrickSrcId ORDER BY date_format(cast(DateModification as timestamp),'yyyyMMdd') DESC) AS rowNum
    FROM dedup_UNIVERSAL_AccountTerritory)
WHERE rowNum = 1;

CREATE OR REPLACE TEMPORARY VIEW dedup_UNIVERSAL_SalesTerritory_Parent
AS
SELECT *
FROM (
    SELECT
    sha1(CONCAT_WS('_', SalesTerritorySrcId, Country)) AS hashKey,
    sha1(CONCAT_WS('_', SalesTerritorySrcId, Country)) AS SemanticHashKey,
    concat('$source','_',country,'_', SalesTerritorySrcId) as SalesTerritoryId,
    SalesTerritorySrcId,
    NULL as ParentTerritoryId,
    NULL AS ParentTerritorySrcId,
    date_id,
    Country,
    IsDeleted, 
    LastModifiedDate,
    DateModification,
    SalesTerritorySrcId AS TerritoryName,
    1 AS isParent,
    Source_Filename,
    DQ,
    DQR,
    ROW_NUMBER() OVER (PARTITION BY Country, SalesTerritorySrcId ORDER BY date_format(cast(DateModification as timestamp),'yyyyMMdd') DESC) AS rowNum
    FROM dedup_UNIVERSAL_AccountTerritory)
WHERE rowNum = 1;

CREATE OR REPLACE TEMPORARY VIEW dedup_UNIVERSAL_Parent_Child_union
AS
SELECT * FROM dedup_UNIVERSAL_SalesTerritory_Parent
UNION ALL
SELECT * FROM dedup_UNIVERSAL_Brick_Child;