MERGE INTO $environment.sales_pharma_cockpit_gold.mart_distributor as TRG
USING merge_final
AS SRC
ON TRG.DistributorId  = SRC.DISTRIBUTOR_ID and TRG.Source='Cegedim 46 File' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
   ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.Source_Filename,
DistributorId=SRC.DISTRIBUTOR_ID,
DistributorSrcId=SRC.DISTRIBUTOR_ID_SRC,
IsDeleted=False,
IsActive=SRC.STATUS,
DistributorName=SRC.DISTRIBUTOR,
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
SRC.DISTRIBUTOR_ID,
SRC.DISTRIBUTOR_ID_SRC,
False,
STATUS,
SRC.DISTRIBUTOR,
NULL,
NULL,
NULL,
SRC.Country,
NULL,
NULL
)
	
	
