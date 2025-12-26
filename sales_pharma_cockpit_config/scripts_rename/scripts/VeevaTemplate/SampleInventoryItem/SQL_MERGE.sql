MERGE INTO $environment.SampleInventoryItem TGT
USING staging_SampleInventoryItem as SRC
ON TGT.SampleInventoryItemSrcId = SRC.SampleInventoryItemSrcId
    and TGT.Source='$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.SampleInventoryItemSrcId = SRC.SampleInventoryItemSrcId,
TGT.SampleInventoryItemId = SRC.SampleInventoryItemId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.Count = SRC.Count,
TGT.Difference = SRC.Difference,
TGT.ExpectedQuantity = SRC.ExpectedQuantity,
TGT.ExpirationDate = SRC.ExpirationDate,
TGT.SampleInventorySrcId = SRC.SampleInventorySrcId,
TGT.SampleInventoryId = SRC.SampleInventoryId,
TGT.SampleLotSrcId = SRC.SampleLotSrcId,
TGT.SampleLotId = SRC.SampleLotId,
TGT.ReasonForDifference = SRC.ReasonForDifference,
TGT.UnitofMeasurement = SRC.UnitofMeasurement,
TGT.Source = SRC.Source,
TGT.Country = SRC.Country,
TGT.ETLDate = SRC.ETLDate,
TGT.SourceFile = SRC.SourceFile,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR

WHEN NOT MATCHED THEN
INSERT
(
TGT.SampleInventoryItemSrcId,
TGT.SampleInventoryItemId,
TGT.IsDeleted,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.Count,
TGT.Difference,
TGT.ExpectedQuantity,
TGT.ExpirationDate,
TGT.SampleInventorySrcId,
TGT.SampleInventoryId,
TGT.SampleLotSrcId,
TGT.SampleLotId,
TGT.ReasonForDifference,
TGT.UnitofMeasurement,
TGT.Source,
TGT.Country,
TGT.ETLDate,
TGT.SourceFile,
TGT.DQ,
TGT.DQR
)
VALUES
(
SRC.SampleInventoryItemSrcId,
SRC.SampleInventoryItemId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Count,
SRC.Difference,
SRC.ExpectedQuantity,
SRC.ExpirationDate,
SRC.SampleInventorySrcId,
SRC.SampleInventoryId,
SRC.SampleLotSrcId,
SRC.SampleLotId,
SRC.ReasonForDifference,
SRC.UnitofMeasurement,
SRC.Source,
SRC.Country,
SRC.ETLDate,
SRC.SourceFile,
SRC.DQ,
SRC.DQR
)