MERGE INTO mart.ProductMetricsHistory_2 AS TGT
USING merge_final AS SRC
ON TGT.ProdMetricsId=SRC.ProdMetricsId AND 
TGT.StartDate=SRC.StartDate AND
TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET

--If hash key new insert
ProdMetricsId =SRC.ProdMetricsId,
  ProdMetricsSrcId=SRC.ProdMetricsSrcId ,
  StartDate=SRC.StartDate ,
  EndDate=SRC.EndDate ,
  HashKey=SRC.HashKey ,
  IsDeleted =SRC.IsDeleted,
  Name =SRC.Name,
  CurrencyIsoCode =SRC.CurrencyIsoCode,
  CreatedDate =SRC.CreatedDate,
  CreatedById=SRC.CreatedById ,
  LastModifiedDate=SRC.LastModifiedDate ,
  LastModifiedById=SRC.LastModifiedById ,
  ExecPersonId=SRC.ExecPersonId ,
  ExecPersonSrcId=SRC.ExecPersonSrcId ,
  ProductGroupId=SRC.ProductGroupId,
  ProductGroupSrcId =SRC.ProductGroupSrcId,
  External_ID=SRC.External_ID ,
  Detail_Group =SRC.Detail_Group,
  BrandPotential =SRC.BrandPotential,
  RB_Brand_Advocacy=SRC.RB_Brand_Advocacy ,
  Stage1_BrandAdvocacy=SRC.Stage1_BrandAdvocacy ,
  Stage2_BrandAdvocacy =SRC.Stage2_BrandAdvocacy,
  Stage3_BrandAdvocacy =SRC.Stage3_BrandAdvocacy,
  Stage4_BrandAdvocacy=SRC.Stage4_BrandAdvocacy ,
  BTR1=SRC.BTR1,
  BTR2=SRC.BTR2,
  BTR3=SRC.BTR3,
  Source_Filename=SRC.Source_Filename ,
  ETLDate=SRC.ETLDate ,
  Source =SRC.Source,
  Country=SRC.Country ,
  DQ =SRC.DQ,
  DQR =SRC.DQR

WHEN NOT MATCHED THEN INSERT
(
  ProdMetricsId ,
  ProdMetricsSrcId ,
  StartDate ,
  EndDate ,
  HashKey ,
  IsDeleted ,
  Name ,
  CurrencyIsoCode ,
  CreatedDate ,
  CreatedById ,
  LastModifiedDate ,
  LastModifiedById ,
  ExecPersonId ,
  ExecPersonSrcId ,
  ProductGroupId ,
  ProductGroupSrcId ,
  External_ID ,
  Detail_Group ,
  BrandPotential ,
  RB_Brand_Advocacy ,
  Stage1_BrandAdvocacy ,
  Stage2_BrandAdvocacy ,
  Stage3_BrandAdvocacy ,
  Stage4_BrandAdvocacy ,
  BTR1,
  BTR2,
  BTR3,
  Source_Filename ,
  ETLDate ,
  Source ,
  Country ,
  DQ ,
  DQR 
)
VALUES
(
SRC.ProdMetricsId ,
SRC.ProdMetricsSrcId ,
SRC.StartDate ,
SRC.EndDate ,
SRC.HashKey ,
SRC.IsDeleted ,
SRC.Name ,
SRC.CurrencyIsoCode ,
SRC.CreatedDate ,
SRC.CreatedById ,
SRC.LastModifiedDate ,
SRC.LastModifiedById ,
SRC.ExecPersonId ,
SRC.ExecPersonSrcId ,

SRC.ProductGroupId ,
SRC.ProductGroupSrcId ,

SRC.External_ID ,

SRC.Detail_Group ,

SRC.BrandPotential ,
SRC.RB_Brand_Advocacy ,
SRC.Stage1_BrandAdvocacy ,
SRC.Stage2_BrandAdvocacy ,
SRC.Stage3_BrandAdvocacy ,
SRC.Stage4_BrandAdvocacy ,
SRC.BTR1,
SRC.BTR2,
SRC.BTR3,
SRC.Source_Filename ,
SRC.ETLDate ,
SRC.Source ,
SRC.Country ,
SRC.DQ ,
SRC.DQR 

)

;

--for records that have same id, we expect the end of one version of a record to be one day earlier
--than the subsqeuent version of that record.
--We know that startDates are accurate because they are based on last modified date.
--The query below will perform this clean operation, extenning end dates of versions in line with
--expectations detailed above.
CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,
hashkey, 
country
FROM (
       SELECT hashkey, -- to merge back in
       LAG(startDate, -1) OVER (PARTITION BY ProdMetricsId ORDER BY startDate) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM mart.ProductMetricsHistory_2 
       WHERE country IN $countries
       AND source ='$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL

;

MERGE INTO mart.ProductMetricsHistory_2 AS TGT
USING fix_end_dates AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate