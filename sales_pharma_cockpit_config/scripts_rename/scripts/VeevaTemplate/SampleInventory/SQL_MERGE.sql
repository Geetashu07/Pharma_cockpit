MERGE INTO $environment.SampleInventory TGT
USING staging_SampleInventory as SRC
ON TGT.SampleInventorySrcId = SRC.SampleInventorySrcId
    and TGT.Source='$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.SampleInventorySrcId = SRC.SampleInventorySrcId,
TGT.SampleInventoryId = SRC.SampleInventoryId,
TGT.SalesRepSrcId = SRC.SalesRepSrcId,
TGT.SalesRepId = SRC.SalesRepId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.InventoryName = SRC.InventoryName,
TGT.IsAudit = SRC.IsAudit,
TGT.InventoryDateTime = SRC.InventoryDateTime,
TGT.InventoryFor = SRC.InventoryFor,
TGT.InventoryFromDate = SRC.InventoryFromDate,
TGT.InventoryType = SRC.InventoryType,
TGT.MobileCreatedDateTime = SRC.MobileCreatedDateTime,
TGT.MoblieLastModifiedDateTime = SRC.MoblieLastModifiedDateTime,
TGT.PreviousInventoryDateTime = SRC.PreviousInventoryDateTime,
TGT.Status_LOV = SRC.Status_LOV,
TGT.SubmittedDate = SRC.SubmittedDate,
TGT.IsSubmitted = SRC.IsSubmitted,
TGT.Source = SRC.Source,
TGT.Country = SRC.Country,
TGT.ETLDate = SRC.ETLDate,
TGT.SourceFile = SRC.SourceFile,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR

WHEN NOT MATCHED THEN
INSERT
(
TGT.SampleInventorySrcId,
TGT.SampleInventoryId,
TGT.SalesRepSrcId,
TGT.SalesRepId,
TGT.IsDeleted,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.InventoryName,
TGT.IsAudit,
TGT.InventoryDateTime,
TGT.InventoryFor,
TGT.InventoryFromDate,
TGT.InventoryType,
TGT.MobileCreatedDateTime,
TGT.MoblieLastModifiedDateTime,
TGT.PreviousInventoryDateTime,
TGT.Status_LOV,
TGT.SubmittedDate,
TGT.IsSubmitted,
TGT.Source,
TGT.Country,
TGT.ETLDate,
TGT.SourceFile,
TGT.DQ,
TGT.DQR
)
VALUES
(
SRC.SampleInventorySrcId,
SRC.SampleInventoryId,
SRC.SalesRepSrcId,
SRC.SalesRepId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.InventoryName,
SRC.IsAudit,
SRC.InventoryDateTime,
SRC.InventoryFor,
SRC.InventoryFromDate,
SRC.InventoryType,
SRC.MobileCreatedDateTime,
SRC.MoblieLastModifiedDateTime,
SRC.PreviousInventoryDateTime,
SRC.Status_LOV,
SRC.SubmittedDate,
SRC.IsSubmitted,
SRC.Source,
SRC.Country,
SRC.ETLDate,
SRC.SourceFile,
SRC.DQ,
SRC.DQR
)