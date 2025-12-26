MERGE INTO $environment.SampleLot TGT
USING staging_SampleLot as SRC
ON TGT.SampleLotSrcId = SRC.SampleLotSrcId
    and TGT.Source = '$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET 
TGT.SampleLotSrcId = SRC.SampleLotSrcId,
TGT.SampleLotId = SRC.SampleLotId,
TGT.SalesRepSrcID = SRC.SalesRepSrcID,
TGT.SalesRepId = SRC.SalesRepId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.IsActive = SRC.IsActive,
TGT.CalculatedQuantity = SRC.CalculatedQuantity,
TGT.ExpirationDate = SRC.ExpirationDate,
TGT.ExecProductSrcID = SRC.ExecProductSrcID,
TGT.ExecProductID = SRC.ExecProductID,
TGT.SampleName = SRC.SampleName,
TGT.SampleLotName=SRC.SampleLotName,
TGT.UnitOfMeasurement = SRC.UnitOfMeasurement,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.Source = SRC.Source,
TGT.Country = SRC.Country,
TGT.ETLDate = SRC.ETLDate,
TGT.SourceFile = SRC.SourceFile,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR

WHEN NOT MATCHED THEN
INSERT
(
TGT.SampleLotSrcId,
TGT.SampleLotId,
TGT.SalesRepSrcID,
TGT.SalesRepId,
TGT.IsDeleted,
TGT.IsActive,
TGT.CalculatedQuantity,
TGT.ExpirationDate,
TGT.ExecProductSrcID,
TGT.ExecProductID,
TGT.SampleName,
TGT.SampleLotName,
TGT.UnitOfMeasurement,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.Source,
TGT.Country,
TGT.ETLDate,
TGT.SourceFile,
TGT.DQ,
TGT.DQR
)
VALUES
(
SRC.SampleLotSrcId,
SRC.SampleLotId,
SRC.SalesRepSrcID,
SRC.SalesRepId,
SRC.IsDeleted,
SRC.IsActive,
SRC.CalculatedQuantity,
SRC.ExpirationDate,
SRC.ExecProductSrcID,
SRC.ExecProductID,
SRC.SampleName,
SRC.SampleLotName,
SRC.UnitOfMeasurement,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Source,
SRC.Country,
SRC.ETLDate,
SRC.SourceFile,
SRC.DQ,
SRC.DQR
)