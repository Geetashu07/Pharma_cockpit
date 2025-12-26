MERGE INTO mart.distributor AS TRG
USING merge_final AS SRC
ON TRG.DistributorId  = SRC.DistributorId AND TRG.Source='$source' AND TRG.Country IN $countries AND TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
  ETLDate = SRC.ETLDate,
  Source = SRC.Source,
  SourceFile = SRC.Source_Filename,
  DistributorId = SRC.DistributorId,
  DistributorSrcId=SRC.DistributorSrcId,
  IsDeleted = SRC.IsDeleted,
  IsActive=SRC.isActive,
  DistributorName=SRC.DistributorName,
  CreatedDate=SRC.CreatedDate,
  LastModifiedDate=SRC.LastModifiedDate,
  DistributorCode=SRC.DistributorCode,
  Country=SRC.Country,
  DQ=NULL,
  DQR=NULL

WHEN NOT MATCHED THEN 
INSERT 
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
  DQR)
VALUES
  (SRC.ETLDate,
  SRC.Source,
  SRC.Source_Filename,
  SRC.DistributorId,
  SRC.DistributorSrcId,
  False,
  SRC.isActive,
  SRC.DistributorName,
  NULL,
  NULL,
  SRC.DistributorCode,
  SRC.Country,
  NULL,
  NULL
  )

	
