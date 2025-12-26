MERGE INTO mart.account_extn as TRG
USING staging_rating
AS SRC
ON TRG.AccountId  = SRC.AccountId and TRG.Source='Cegedim 46 File' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
AccountId=SRC.AccountId,
AccountSrcId=SRC.AccountSrcId,
MeasureName=SRC.MeasureName,
MeasureValue=SRC.MeasureValue,
MeasureDescription = SRC.MeasureDescription,
Country=SRC.Country,
DQ=NULL,
DQR=NULL

WHEN NOT MATCHED
THEN INSERT 
    (ETLDate,
Source,
SourceFile,
AccountId,
AccountSrcId,
MeasureName,
MeasureValue,
MeasureDescription,
Country,
DQ,
DQR


)

VALUES
(SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.AccountId,
SRC.AccountSrcId,
SRC.MeasureName,
SRC.MeasureValue,
MeasureDescription,
SRC.Country,
NULL,
NULL
)