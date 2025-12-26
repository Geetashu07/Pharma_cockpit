MERGE INTO $environment.SampleReceipt TGT
USING staging_SampleReceipt as SRC
ON TGT.SampleReceiptSrcId = SRC.SampleReceiptSrcId
    and TGT.Source='$source'
    and TGT.country in $countries
    and TGT.country = SRC.country
WHEN MATCHED THEN UPDATE SET 
TGT.SampleReceiptSrcId = SRC.SampleReceiptSrcId,
TGT.SampleReceiptId = SRC.SampleReceiptId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.SampleTransactionComments = SRC.SampleTransactionComments,
TGT.ConfirmedQuantity = SRC.ConfirmedQuantity,
TGT.Quantity = SRC.Quantity,
TGT.SampleLotSrcId = SRC.SampleLotSrcId,
TGT.SampleLotId = SRC.SampleLotId,
TGT.ReceiptComments = SRC.ReceiptComments,
TGT.IsReceived = SRC.IsReceived,
TGT.SampleTransactionSrcId = SRC.SampleTransactionSrcId,
TGT.SampleTransactionId = SRC.SampleTransactionId,
TGT.TransferredDate = SRC.TransferredDate,
TGT.TransferredFromName = SRC.TransferredFromName,
TGT.TransferredFrom = SRC.TransferredFrom,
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
TGT.SampleReceiptSrcId,
TGT.SampleReceiptId,
TGT.IsDeleted,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.SampleTransactionComments,
TGT.ConfirmedQuantity,
TGT.Quantity,
TGT.SampleLotSrcId,
TGT.SampleLotId,
TGT.ReceiptComments,
TGT.IsReceived,
TGT.SampleTransactionSrcId,
TGT.SampleTransactionId,
TGT.TransferredDate,
TGT.TransferredFromName,
TGT.TransferredFrom,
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
SRC.SampleReceiptSrcId,
SRC.SampleReceiptId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.SampleTransactionComments,
SRC.ConfirmedQuantity,
SRC.Quantity,
SRC.SampleLotSrcId,
SRC.SampleLotId,
SRC.ReceiptComments,
SRC.IsReceived,
SRC.SampleTransactionSrcId,
SRC.SampleTransactionId,
SRC.TransferredDate,
SRC.TransferredFromName,
SRC.TransferredFrom,
SRC.UnitofMeasurement,
SRC.Source,
SRC.Country,
SRC.ETLDate,
SRC.SourceFile,
SRC.DQ,
SRC.DQR
)