MERGE INTO $environment.sales_pharma_cockpit_gold.mart_bom as TRG
USING newspage_PH_BOM_DEDUP AS SRC
    ON TRG.BomId = SRC.BomId AND TRG.Source = 'Newspage_PH' AND TRG.Country = SRC.Country 
WHEN MATCHED THEN 
UPDATE SET
  BomId = SRC.BomId
  ,ProductCode = SRC.ProductCode
  ,ChildProductCode = SRC.ChildProductCode
  ,Quantity = SRC.Quantity
  ,AllocPerc = SRC.AllocPerc
  ,LastModifiedDate = try_to_timestamp(SRC.LastModifiedDate, 'yyyyMMdd')
  ,SourceFile = SRC.Source_Filename
  ,ETLDate= SRC.ETLDate
  ,Source = SRC.Source
  ,country = SRC.country
  ,DQ = NULL
  ,DQR = NULL
WHEN NOT MATCHED THEN 
INSERT
  ( 
  BomId
  , ProductCode
  , ChildProductCode
  , Quantity
  , AllocPerc
  , LastModifiedDate
  , SourceFile
  , ETLDate
  , Source
  , country
  , DQ 
  , DQR )
VALUES
  (
  SRC.BomId
  , SRC.ProductCode
  , SRC.ChildProductCode
  , SRC.Quantity
  , SRC.AllocPerc
  , try_to_timestamp(SRC.LastModifiedDate, 'yyyyMMdd')
  , SRC.Source_Filename
  , SRC.ETLDate
  , SRC.Source
  , SRC.country
  , NULL
  , NULL);