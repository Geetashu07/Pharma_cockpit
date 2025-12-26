MERGE INTO $environment.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory as TGT
USING staging_channelpreference as SRC
ON TGT.hashKey=SRC.hashKey AND TGT.Source='$source' AND TGT.Country in $countries AND TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
--If hash key already in target extend to new min and max start dates 
TGT.startDate = ARRAY_MIN(ARRAY(TGT.StartDate, SRC.StartDate)),
TGT.EndDate = ARRAY_MAX(ARRAY(TGT.EndDate, SRC.EndDate)),
TGT.ETLDate = CURRENT_TIMESTAMP()
--If hash key new insert
WHEN NOT MATCHED
THEN INSERT
(
    ChannelPreferenceId,
    ChannelPreferenceSrcId,
	IsDeleted,
	Source,
    Country,
	ExecAccountSrcId,
    ExecAccountId,
	Purpose,
	PriorityChannel1,
	SubChannel1,
	PriorityChannel2,
	SubChannel2,
	PriorityChannel3,
	SubChannel3,
	CreatedDate,
	CreatedBySrcId,
	CreatedById,
	LastModifiedDate,
	HashKey,
	SemanticHashKey,
    StartDate,
    EndDate ,
    ETLDate,
    SourceFile,
	DQ,
	DQR
)
VALUES
(
    SRC.ChannelPreferenceId,
    SRC.ChannelPreferenceSrcId,
	SRC.IsDeleted,
	SRC.Source,
    SRC.Country,
	SRC.ExecAccountSrcId,
    SRC.ExecAccountId,
	SRC.Purpose,
	SRC.PriorityChannel1,
	SRC.SubChannel1,
	SRC.PriorityChannel2,
	SRC.SubChannel2,
	SRC.PriorityChannel3,
	SRC.SubChannel3,
	SRC.CreatedDate,
	SRC.CreatedBySrcId,
	SRC.CreatedById,
	SRC.LastModifiedDate,
	SRC.HashKey,
	SRC.SemanticHashKey,
    SRC.StartDate,
    SRC.EndDate ,
    SRC.ETLDate,
    SRC.SourceFile,
	SRC.DQ,
	SRC.DQR
);

CREATE OR REPLACE TEMP VIEW fix_end_dates AS
SELECT 
--convert to time stamp, subtract one day, convert back to date key
DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') AS newEndDate,
hashkey, 
country
FROM (
       SELECT hashkey, -- to merge back in
       LEAD(startDate) OVER (PARTITION BY ChannelPreferenceId ORDER BY StartDate ) AS nextStartDate, --identify startdate of next record version
       country --to merge back in (mandatory, some records have same hash key diff country)
       FROM $environment.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory 
       WHERE country IN $countries
       AND source = '$source'
)
--below is newEndDate, this not null prevents the last version of a record being updated to null (next version doesnt exist!)
WHERE DATE_FORMAT(DATE_SUB(to_timestamp(CAST(nextStartDate AS STRING), 'yyyyMMdd'),1), 'yyyyMMdd') IS NOT NULL
;


MERGE INTO $environment.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory AS TGT
USING fix_end_dates AS SRC
ON TGT.hashKey = SRC.hashKey
AND TGT.country = SRC.country
AND TGT.country in $countries
AND TGT.source = '$source'
WHEN MATCHED THEN UPDATE SET
TGT.EndDate = SRC.NewEndDate;