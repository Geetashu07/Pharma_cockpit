MERGE INTO $environment.sales_pharma_cockpit_gold.prescriber_global_reckitt_markets AS TGT
USING DEDUP_market_definition AS SRC
ON TGT.ProductCode=SRC.ProductCode AND 
   TGT.SKU=SRC.SKU AND 
   (TGT.Country=SRC.Country OR (TGT.Country is null AND SRC.Country is null)) AND 
   (TGT.ManufacturerInitials = SRC.ManufacturerInitials OR (TGT.ManufacturerInitials is null AND SRC.ManufacturerInitials is null)) AND
   TGT.country IN $countries
WHEN MATCHED THEN UPDATE SET
TGT.Brand = SRC.Brand,
TGT.ManufacturerName = SRC.ManufacturerName,
TGT.BU = SRC.BU,
TGT.Category = SRC.Category,
TGT.Segment = SRC.Segment,
TGT.SubSegment = SRC.SubSegment,
TGT.Stage = SRC.Stage,
TGT.Form = SRC.Form,
TGT.Source = SRC.Source,
TGT.SubSource = SRC.SubSource,
TGT.ETLDate = CURRENT_TIMESTAMP(),
TGT.SourceFile = SRC.SourceFile
WHEN NOT MATCHED THEN INSERT 
(Country,
ProductCode,
BU,
SKU,
Brand,
ManufacturerInitials,
ManufacturerName,
Category, 
Segment,
SubSegment,
Stage,
Form,
Source,
SubSource,
ETLDate,
SourceFile
)
VALUES
(SRC.Country,
SRC.ProductCode,
SRC.BU,
SRC.SKU,
SRC.Brand,
SRC.ManufacturerInitials,
SRC.ManufacturerName,
SRC.Category, 
SRC.Segment,
SRC.SubSegment,
SRC.Stage,
SRC.Form,
SRC.Source,
SRC.SubSource,
CURRENT_TIMESTAMP(),
SRC.SourceFile
)