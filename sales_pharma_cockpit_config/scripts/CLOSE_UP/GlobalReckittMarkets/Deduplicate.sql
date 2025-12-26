CREATE OR REPLACE TEMPORARY VIEW DEDUP_market_definition AS
SELECT * FROM (
    SELECT *, 
           ROW_NUMBER() OVER (PARTITION BY Country, ProductCode, SKU, ManufacturerInitials 
                              ORDER BY record_date DESC) AS rowNum
    FROM (
        SELECT
            Country,
            ProductCode,
            TRIM(SKU) AS SKU,
            Brand,
            ManufacturerInitials,
            ManufacturerName,
            BU,
            Category, 
            Segment,
            SubSegment,
            Stage,
            Form,
            Source,
            SubSource,
            Source_Filename AS SourceFile,
            CAST(SPLIT(SPLIT(Source_Filename, 'date_id=')[1], '/')[0] AS INT) as record_date
            from LAND_MarketDefinition
            where Country IN $countries
        )
)
WHERE rowNum =1;