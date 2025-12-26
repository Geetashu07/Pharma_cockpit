CREATE OR REPLACE TEMPORARY VIEW dedup_UNIVERSAL_AccountTerritory
AS
SELECT 
  sha1(CONCAT_WS('_', AccountTerritorySrcId, IsDeleted, Country, ExternalId1)) AS hashKey,
  sha1(CONCAT_WS('_', AccountTerritorySrcId, IsDeleted, Country, ExternalId1)) AS SemanticHashKey,
  concat('$source','_',country,'_', AccountTerritorySrcId,'_',ExternalId1) as AccountTerritoryId,
  concat(AccountTerritorySrcId,'_',ExternalId1) as AccountTerritorySrcId,
  concat('$source','_',country,'_', ExecAccountSrcId) as ExecAccountId,
  ExecAccountSrcId,
  concat('$source','_',country,'_', SalesTerritorySrcId) as SalesTerritoryId,
  SalesTerritorySrcId,
  concat('$source','_',country,'_', BrickSrcId) as BrickId,
  BrickSrcId,
  date_id,
  Country,
  IsDeleted,
  DateModification,
  LastModifiedDate,
  Name,
  SourceFile,
  DQ,
  DQR
 FROM 
(
    SELECT 
    ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(SPLIT(AccountTerritorySrcId, '_')[1]),char(10),''),char(13),'')), Country, ExternalId1, IsDeleted) ORDER BY SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) DESC, RTRIM('.txt',RIGHT(Source_Filename, 10)) DESC) AS rowNum,    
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
    Source_Filename as SourceFile,
    NULL as DQ,
    NULL as DQR
  FROM  LAND_UNIVERSAL_AccountTerritory
  WHERE SalesTerritorySrcId IS NOT NULL AND ExternalId1 IS NOT NULL)
WHERE rowNum = 1;