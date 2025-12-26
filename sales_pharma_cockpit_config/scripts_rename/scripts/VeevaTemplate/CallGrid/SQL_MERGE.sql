MERGE INTO mart.CallGridHistory as TGT
USING staging_callgrid as SRC
ON TGT.startDate=SRC.startDate 
AND tgt.CallGridID=SRC.CallGridID
AND TGT.Source='$source' 
AND TGT.Country in $countries
AND TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.CallGridSrcID=SRC.CallGridSrcID,
TGT.CallGridID=SRC.CallGridID,
TGT.SalesRepSrcId=SRC.SalesRepSrcId,
TGT.SalesRepId=SRC.SalesRepId,
TGT.IsDeleted=SRC.IsDeleted,
TGT.CallGridName=SRC.CallGridName,
TGT.CurrencyIsoCode=SRC.CurrencyIsoCode,
TGT.CreatedDate=SRC.CreatedDate,
TGT.CreatedBySrcId=SRC.CreatedBySrcId,
TGT.CreatedById=SRC.CreatedById,
TGT.LastModifiedDate=SRC.LastModifiedDate,
TGT.AccountType=SRC.AccountType,
TGT.ParentRecordType=SRC.ParentRecordType,
TGT.SecondaryMedicalSpeciality=SRC.SecondaryMedicalSpeciality,
TGT.PrimaryMedicalSpeciality=SRC.PrimaryMedicalSpeciality,
TGT.Country=SRC.Country,
TGT.Department=SRC.Department,
TGT.Priority=SRC.Priority,
TGT.ProductSrcId=SRC.ProductSrcId,
TGT.ProductId=SRC.ProductId,
TGT.RecordType=SRC.RecordType,
TGT.Visit=SRC.Visit,
TGT.CycleTeam=SRC.CycleTeam,
TGT.Source=SRC.Source,
TGT.ETLDate=SRC.ETLDate,
TGT.HashKey=SRC.HashKey,
TGT.semanticHashKey=SRC.semanticHashKey,
TGT.SourceFile=SRC.SourceFile,
TGT.StartDate=SRC.StartDate,
TGT.EndDate=SRC.EndDate,
TGT.DQ=SRC.DQ,
TGT.DQR=SRC.DQR

WHEN NOT MATCHED
THEN INSERT (
CallGridSrcID,
CallGridID,
SalesRepSrcId,
SalesRepId,
IsDeleted,
CallGridName,
CurrencyIsoCode,
CreatedDate,
CreatedBySrcId,
CreatedById,
LastModifiedDate,
AccountType,
ParentRecordType,
SecondaryMedicalSpeciality,
PrimaryMedicalSpeciality,
Country,
Department,
Priority,
ProductSrcId,
ProductId,
RecordType,
Visit,
CycleTeam,
Source,
ETLDate,
HashKey,
semanticHashKey,
SourceFile,
StartDate,
EndDate,
DQ,
DQR
)
VALUES
(
SRC.CallGridSrcID,
SRC.CallGridID,
SRC.SalesRepSrcId,
SRC.SalesRepId,
SRC.IsDeleted,
SRC.CallGridName,
SRC.CurrencyIsoCode,
SRC.CreatedDate,
SRC.CreatedBySrcId,
SRC.CreatedById,
SRC.LastModifiedDate,
SRC.AccountType,
SRC.ParentRecordType,
SRC.SecondaryMedicalSpeciality,
SRC.PrimaryMedicalSpeciality,
SRC.Country,
SRC.Department,
SRC.Priority,
SRC.ProductSrcId,
SRC.ProductId,
SRC.RecordType,
SRC.Visit,
SRC.CycleTeam,
SRC.Source,
SRC.ETLDate,
SRC.HashKey,
SRC.semanticHashKey,
SRC.SourceFile,
SRC.StartDate,
SRC.EndDate,
SRC.DQ,
SRC.DQR)
;

CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,startDate,CallGridID,
hashkey, 
country
FROM (
       SELECT hashkey,startDate,CallGridID, -- to merge back in
       LAG(startDate,-1) OVER (PARTITION BY CallGridID ORDER BY StartDate ) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM mart.CallGridHistory 
       WHERE country IN $countries
       AND source = '$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL
;



MERGE INTO mart.CallGridHistory AS TGT
USING fix_end_dates AS SRC
ON TGT.startDate = SRC.startDate
AND TGT.country = SRC.country
AND TGT.CallGridID = SRC.CallGridID
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate