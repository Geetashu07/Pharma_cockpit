MERGE INTO mart.distributor as TRG
USING merge_final
AS SRC
ON TRG.DistributorId  = SRC.DistributorId and TRG.Source='Universal' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
   ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.Source_Filename,
DistributorId=SRC.DistributorId,
DistributorSrcId=SRC.DistributorSrcId,
IsDeleted=False,
IsActive=SRC.STATUS,
DistributorName=SRC.DistributorName,
CreatedDate=NULL,
LastModifiedDate=NULL,
DistributorCode=NULL,
Country=SRC.Country,
DQ=NULL,
DQR=NULL


WHEN NOT MATCHED
THEN INSERT 
    (ETLDate,
Source,
SourceFile,
DistributorId,
DistributorSrcId,
IsDeleted,
IsActive,
DistributorName,
CreatedDate,
LastModifiedDate,
DistributorCode,
Country,
DQ,
DQR


)

VALUES
    (SRC.ETLDate,
SRC.Source,
SRC.Source_Filename,
SRC.DistributorId,
SRC.DistributorSrcId,
False,
STATUS,
SRC.DistributorName,
NULL,
NULL,
NULL,
SRC.Country,
NULL,
NULL
)
	
	
