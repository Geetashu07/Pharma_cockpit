create or replace temp view stage_channelpreference_1
as
select
	SHA1(CONCAT_WS(
        "_",
        a.ChannelPreferenceSrcId,
	    a.IsDeleted,
        b.Country,
	    a.ExecAccountSrcId,
	    a.Purpose,
	    a.PriorityChannel1,
	    a.SubChannel1,
	    a.PriorityChannel2,
	    a.SubChannel2,
	    a.PriorityChannel3,
	    a.SubChannel3,
		a.CreatedById,
		DATE_FORMAT(CAST(LastModifiedDate as TIMESTAMP), 'yyyyMMdd'))) as HashKey,
    SHA1(CONCAT_WS(
        "_",
        a.ChannelPreferenceSrcId,
	    a.IsDeleted,
        b.Country,
	    a.ExecAccountSrcId,
	    a.Purpose,
	    a.PriorityChannel1,
	    a.SubChannel1,
	    a.PriorityChannel2,
	    a.SubChannel2,
	    a.PriorityChannel3,
	    a.SubChannel3,
		a.CreatedById)) as SemanticHashKey,
    a.ChannelPreferenceSrcId,
    concat(a.Source, "_", b.Country, "_", a.ChannelPreferenceSrcId) as ChannelPreferenceId,
	a.IsDeleted,
	a.Source,
    b.Country,
	a.ExecAccountSrcId,
    concat(a.Source, "_", b.Country, "_", a.ExecAccountSrcId) as ExecAccountId,
	a.Purpose,
	a.PriorityChannel1,
	a.SubChannel1,
	a.PriorityChannel2,
	a.SubChannel2,
	a.PriorityChannel3,
	a.SubChannel3,
	a.CreatedDate,
	a.CreatedById as CreatedBySrcId,
	concat(a.Source, "_", b.Country, "_",a.CreatedById) as CreatedById,
	a.LastModifiedDate,
    a.DATE_ID,
    a.SourceFile
from dedup_channelpreference a
left join (select distinct Country,PersonSrcId from $environment.PersonHistory
            where Source = '$source' and Country in $countries) b on a.ExecAccountSrcId = b.PersonSrcId
where b.Country in $countries;


CREATE OR REPLACE TEMP VIEW startEnd AS
--Use earliest last modified date to determine start of record, last time it was visible to determine end
SELECT HashKey, DATE_FORMAT(CAST(MIN(LastModifiedDate) as TIMESTAMP), 'yyyyMMdd') AS StartDate, MAX(date_id)  AS EndDate
FROM stage_channelpreference_1
GROUP BY hashKey
;


CREATE OR REPLACE TEMP VIEW stage_channelpreference_2 AS
SELECT * from (
SELECT
	ChannelPreferenceSrcId,
    ChannelPreferenceId,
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
	t1.HashKey,
	SemanticHashKey,
    t1.StartDate,
    t1.EndDate ,
    current_timestamp as ETLDate,
    SourceFile,
	NULL AS DQ,
	NULL AS DQR
FROM startEnd t1
LEFT JOIN stage_channelpreference_1 t2
    ON t1.HashKey = t2.HashKey
    AND t1.EndDate = t2.DATE_ID
WHERE country in $countries )  ;


--if the record is updated on same day, pick the latest version of record for that day
CREATE OR REPLACE TEMP VIEW staging_channelpreference  AS
Select * from ( 
Select ChannelPreferenceSrcId,
    ChannelPreferenceId,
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
    current_timestamp as ETLDate,
    SourceFile,
	NULL AS DQ,
	NULL AS DQR, 
	row_number() OVER (PARTITION BY ChannelPreferenceId, StartDate ORDER BY LastmodifiedDate desc) as row_num  
from stage_channelpreference_2) a where row_num = 1 