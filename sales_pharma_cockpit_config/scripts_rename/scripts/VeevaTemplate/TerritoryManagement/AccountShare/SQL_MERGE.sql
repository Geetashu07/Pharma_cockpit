MERGE INTO mart.AccountTerritoryHistory_2 AS TGT
USING merge_final AS SRC
ON TGT.startDate=SRC.startDate 
AND TGT.AccountTerritoryId=SRC.AccountTerritoryId
AND TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET

AccountTerritoryId=SRC.AccountTerritoryId
,SalesTerritoryId=SRC.SalesTerritoryId
,ExecAccountId=SRC.ExecAccountId
,Source=SRC.Source
,ETLDate=SRC.ETLDate
,AccountTerritorySrcId=SRC.AccountTerritorySrcId
,RowCause=SRC.RowCause
,OwnerId=SRC.OwnerId
,IsDeleted=SRC.IsDeleted
,StartDate=SRC.StartDate
,EndDate=SRC.EndDate
,CreatedDate=SRC.CreatedDate
,CreatedById=SRC.CreatedById
,LastModifiedDate=SRC.LastModifiedDate
,LastModifiedById=SRC.LastModifiedById
,ExecAccountSrcId=SRC.ExecAccountSrcId
,SalesTerritorySrcId=SRC.SalesTerritorySrcId
,RBTarget = SRC.RBTarget
,Country=SRC.Country
,SourceFile=SRC.SourceFile
,HashKey=SRC.HashKey
,SemanticHashKey= SRC.SemanticHashKey
,DQ=SRC.DQ
,DQR=SRC.DQR
,OwnerSrcId=SRC.OwnerSrcId

--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(
AccountTerritoryId
,SalesTerritoryId
,ExecAccountId
,Source
,ETLDate
,AccountTerritorySrcId
,RowCause
,OwnerId
,IsDeleted
,StartDate
,EndDate
--,Islatest
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,ExecAccountSrcId
,SalesTerritorySrcId
,RBTarget
,Country
,SourceFile
,HashKey
,SemanticHashKey
,DQ
,DQR
,OwnerSrcId
)
VALUES
(
SRC.AccountTerritoryId
,SRC.SalesTerritoryId
,SRC.ExecAccountId
,SRC.Source
,SRC.ETLDate
,SRC.AccountTerritorySrcId
,SRC.RowCause
,SRC.OwnerId
,SRC.IsDeleted
,SRC.StartDate
,SRC.EndDate
--,SRC.Islatest
,SRC.CreatedDate
,SRC.CreatedById
,SRC.LastModifiedDate
,SRC.LastModifiedById
,SRC.ExecAccountSrcId
,SRC.SalesTerritorySrcId
,SRC.RBTarget
,SRC.Country
,SRC.SourceFile
,SRC.HashKey
,SRC.SemanticHashKey
,SRC.DQ
,SRC.DQR
,SRC.OwnerSrcId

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
startDate,
AccountTerritoryId,
hashkey,
country
FROM (
       SELECT hashkey,startDate,AccountTerritoryId, -- to merge back in
       LAG(startDate, -1) OVER (PARTITION BY AccountTerritoryId ORDER BY startDate) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM  mart.AccountTerritoryHistory_2
       WHERE country IN $countries
       AND source ='$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL

;

MERGE INTO  mart.AccountTerritoryHistory_2 AS TGT
USING fix_end_dates AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate;