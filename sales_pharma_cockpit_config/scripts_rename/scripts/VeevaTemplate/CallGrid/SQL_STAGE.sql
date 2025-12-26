CREATE OR REPLACE TEMP VIEW staging_1 AS
SELECT *,
    sha1(CONCAT_WS('_', CallGridSrcID, SalesRepSrcId, IsDeleted, CallGridName, CreatedBySrcId, AccountType, ParentRecordType, SecondaryMedicalSpeciality, PrimaryMedicalSpeciality,Country,Department,Priority, ProductSrcId,RecordType,Visit, CycleTeam, LEFT(LastModifiedDate,10) )) AS hashKey,
    sha1(CONCAT_WS('_', CallGridSrcID, SalesRepSrcId,IsDeleted, CallGridName, CreatedBySrcId, AccountType, ParentRecordType, SecondaryMedicalSpeciality, PrimaryMedicalSpeciality,Country,Department,Priority,  ProductSrcId,RecordType,Visit,  CycleTeam) ) AS semanticHashKey
FROM dedup_callgrid;


--For each unique record (hash key) determine the  latest date the record can be found in archive (for end date)
--use the earliest lastmodified date for start date of record (earliest because sometimes a record has lastmodified
--date updated without any of the columns used to create hash key changing)

CREATE OR REPLACE TEMP VIEW startEnd AS
--Use last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey,DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM staging_1
GROUP BY hashKey

;


create or replace temporary view staging_2 as    
select  
CallGridSrcID,
concat('$source','_',Country,'_', CallGridSrcID) as CallGridID,
SalesRepSrcId,
concat('$source','_',Country,'_', SalesRepSrcId) as SalesRepId,
IsDeleted,
CallGridName,
CurrencyIsoCode,
CreatedDate,
CreatedBySrcId,
concat('$source','_',Country,'_', CreatedBySrcId) as CreatedById,
LastModifiedDate,
SystemModstamp,
AccountType,
ParentRecordType,
SecondaryMedicalSpeciality,
PrimaryMedicalSpeciality,
Country,
Department,
Priority,
ProductSrcId,
concat('$source','_',Country,'_', ProductSrcId) as ProductId,
RecordType,
Visit,
CycleTeam,
cast('$source' as STRING) as Source,
current_timestamp as ETLDate,
t1.HashKey,
t2.semanticHashKey,
DATE_ID,
Source_Filename as SourceFile,
t1.StartDate,
t1.EndDate,
NULL AS DQ,
NULL AS DQR
FROM startEnd t1
LEFT JOIN staging_1 t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in  $countries;

--if the record is updated on same day, pick the latest version of record for that day
CREATE OR REPLACE TEMP VIEW staging_callgrid  AS
Select * from ( 
Select  CallGridSrcID, CallGridID, SalesRepSrcId, SalesRepId, IsDeleted, CallGridName, CurrencyIsoCode, CreatedDate, CreatedBySrcId, CreatedById, LastModifiedDate, SystemModstamp, AccountType, ParentRecordType, SecondaryMedicalSpeciality, PrimaryMedicalSpeciality, Country, Department, Priority, ProductSrcId, ProductId, RecordType, Visit, CycleTeam, Source, ETLDate, HashKey, semanticHashKey, DATE_ID, SourceFile, StartDate, EndDate, DQ, DQR, row_number() OVER (PARTITION BY CallGridID, StartDate ORDER BY LastmodifiedDate desc) as row_num  
from staging_2) a where row_num = 1 