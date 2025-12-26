
create or replace temp view merge_final as
Select s.*,
    concat("Veeva_",e.Country,"_",s.DistributorSrcId) AS DistributorId,
    e.IsDeleted,
    e.Name as DistributorName,
    e.CreatedDate,e.LastModifiedDate,e.ExternalId1 as DistributorCode,e.Country 
    from staging_distributor as s 
    join (select * FROM $environment.sales_pharma_cockpit_gold.mart_Account_2 where islatest=True) as e 
    on s.DistributorSrcId=e.ExecAccountSrcId 
    and e.Source = 'Veeva' 
    and e.Country in $countries

;
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_distributor as TRG
USING merge_final
AS SRC
ON TRG.DistributorId  = SRC.DistributorId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
   ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
DistributorId=SRC.DistributorId,
DistributorSrcId=SRC.DistributorSrcId,
IsDeleted=SRC.IsDeleted,
DistributorName=SRC.DistributorName,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
DistributorCode=SRC.DistributorCode,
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
SRC.SourceFile,
SRC.DistributorId,
SRC.DistributorSrcId,
SRC.IsDeleted,
SRC.DistributorName,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.DistributorCode,
SRC.Country,
null,
null
)
	
	














