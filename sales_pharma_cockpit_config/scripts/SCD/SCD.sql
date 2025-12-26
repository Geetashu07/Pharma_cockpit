
-- Checksum is a case insensitive hash of the columns that we expect to change slowly. Adjust as required
-- Note: if you use concat instead of concat_ws and just one of the strings is null then the result returned will be null too

create or replace temporary view staging_checkum as 
select
  *,
  md5(lower(coalesce(concat_ws('',
      {scd_string}
      ),'null'))) as checksum
from staging;

-- Find changes in checksum + define blocks
-- lag(checksum) looks at the next record for a particular TERRITORY_KEY. if there is a change in CheckSum mark as change_set=1
-- sum(change_set) sums the change_sets in order to define the blocks
-- script is generic but requires the UNIQUE ID

create or replace temporary view staging_blocks as      
SELECT
  *,
  coalesce(SUM(change_set) over (PARTITION BY {id_column} ORDER BY {date_column}),0) set_group
FROM (
  SELECT 
    *,
    CASE
      WHEN checksum != lag(checksum) over (PARTITION BY {id_column} ORDER BY {date_column})
      THEN 1 
    END change_set
  FROM staging_checkum );
  

-- Get the first record of each block
-- script is generic but requires the UNIQUE ID

create or replace temporary view staging_changed as  
select * from (
  select
    *,
    row_number() over (partition by ({id_column},set_group) order by {date_column}) as block_num
  from staging_blocks)
  where block_num = 1
  and country in {countries}
  ;
  
  
-- "date_column" is the start date and the "date_column" of the next record is the end date.
-- if there is no next record the enddate will be null (which means it does not have an expiry date!)

create or replace temporary view staging_start_end  as
select 
  set_group,
  {date_column} as start,
  lead({date_column}) over (PARTITION BY {id_column} ORDER BY {date_column}) as end,
  *
from staging_changed;


create or replace temporary view staging_scd as 

select * from (
select *,
	
	case when MatchLeftStart is null then 1  -- leftmatch = 0 
		 when (MatchLeftStart is not null and MatchLeftRow = 1) then 1 -- leftmatch = 1
		 else 0 end as leftflag,
		 
	case when MatchRightStart is null then 1  -- rightmatch = 0 
		 when (MatchRightStart is not null and MatchRightRow = 1) then 1 -- rightmatch = 1
		 else 0 end as rightflag

		from (

select
    stg.start as StartDate,
    coalesce(stg.end,matchright.StartDate) as EndDate,
    null as IsLatest,
    matchleft.startdate as MatchLeftStart,
    matchright.startdate as MatchRightStart,
    matchleft.enddate as MatchLeftEnd,
    matchright.enddate as MatchRightEnd,
    row_number() over (partition by stg.{id_column}, stg.start order by matchleft.rn) as MatchLeftRow,
    row_number() over (partition by stg.{id_column}, stg.start order by matchright.rn) as MatchRightRow,
    case when matchleft.checksum <> stg.checksum then 1 else 0 end as MatchLeftCheck,
    case when matchright.checksum <> stg.checksum then 1 else 0 end as MatchRightCheck,
    stg.*
  from staging_start_end as stg 
  left join (
    select 
      row_number() over (partition by {id_column} order by StartDate desc) as rn,
      *,
      md5(lower(coalesce(concat_ws('',
        {scd_string}
          ),'null'))) as checksum
    from {environment}.{target_table}
    where source = '{source}'
    and country in {countries}
	) as matchleft 
    on
      matchleft.source = '{source}' and    
      stg.set_group = 0 and -- only try matchleft if first record in staging
      stg.{id_column} = matchleft.{id_column} and
      matchleft.StartDate < stg.{date_column}

  left join (
    select 
      row_number() over (partition by {id_column} order by StartDate) as rn,
      *,
      md5(lower(coalesce(concat_ws('',
        {scd_string}
          ),'null'))) as checksum
    from {environment}.{target_table}
    where source = '{source}'
	and country in {countries}    
    ) as matchright 
    on 
      matchright.source = '{source}' and
      stg.end is null and -- only try matchright if last record in staging
      stg.{id_column} = matchright.{id_column} and 
      matchright.StartDate > stg.{date_column}
  ) x
  ) y
where leftflag =1 and rightflag =1
  
;
CACHE TABLE staging_scd
;
create or replace temporary view inserts as 
select * from staging_scd where
      (MatchLeftStart is null and MatchRightStart is null ) -- CASE 1
UNION ALL
select * from staging_scd where
  (MatchLeftStart is not null and MatchRightStart is null and MatchLeftCheck = 1) -- CASE 2
UNION ALL
select * from staging_scd where
  (MatchLeftStart is null and MatchRightStart is not null and MatchRightCheck = 1) -- CASE 4
UNION ALL
select * from staging_scd where
  (MatchLeftStart is not null and MatchRightStart is not null and MatchLeftCheck = 1 and MatchRightCheck = 1) -- CASE 9
  ;

create or replace temporary view UpdateLeft as 
select * from staging_scd where
     (MatchLeftStart is not null and MatchRightStart is null and MatchLeftCheck = 1) -- CASE 2
UNION ALL
select * from staging_scd where
   (MatchLeftStart is not null and MatchRightStart is not null and MatchLeftCheck = 1 and MatchRightCheck = 0) -- CASE 7
UNION ALL
select * from staging_scd where
  (MatchLeftStart is not null and MatchRightStart is not null and MatchLeftCheck = 1 and MatchRightCheck = 1) -- CASE 9
  ;
  
create or replace temporary view UpdateRight as 
select * from staging_scd where
     (MatchLeftStart is null and MatchRightStart is not null and MatchRightCheck = 0) -- CASE 5
UNION ALL
select * from staging_scd where
   (MatchLeftStart is not null and MatchRightStart is not null and MatchLeftCheck = 1 and MatchRightCheck = 0) -- CASE 7
  ;

merge into {environment}.{target_table} as tgt using inserts as src 
on {srcTgtJoinTarget}
  and tgt.StartDate = src.StartDate 
  and tgt.Source = src.Source
  and tgt.Source = '{source}'
  and tgt.Country in {countries} and tgt.Country=src.Country
when matched and tgt.EndDate is null then update set tgt.EndDate = src.EndDate
when not matched then insert (
  {columns} )
values (
  {srcColumns}) ;

merge into {environment}.{target_table} as tgt using UpdateLeft as src
on {srcTgtJoinTarget}
  and tgt.StartDate = src.MatchLeftStart
  and tgt.Source = src.Source
  and tgt.Source = '{source}'
  and tgt.Country in {countries} and tgt.Country=src.Country
when matched then update set
  tgt.EndDate = src.StartDate ;

merge into {environment}.{target_table} as tgt using UpdateRight as src
on 
  {srcTgtJoinTarget}
  and tgt.StartDate = src.MatchRightStart
  and tgt.Source = src.Source
  and tgt.Source = '{source}'
  and tgt.Country in {countries} and tgt.Country=src.Country
when matched then update set
  tgt.StartDate = src.StartDate ;

merge into {environment}.{target_table} as TGT using (
  select
    {id_column},
    Source,
    Country,
    StartDate,
    CASE WHEN row_number() over (partition by {id_column} order by StartDate desc) = 1 THEN 1 ELSE 0 END AS IsLatest
  from {environment}.{target_table}
  where Source = '{source}'
  and country in {countries}
  ) as SRC
on
  tgt.Source = src.Source
  and
  tgt.Source = '{source}'
  and {srcTgtJoinTarget}
  and tgt.StartDate = src.StartDate 
  and tgt.Country in {countries} and tgt.Country=src.Country
when matched then update set
  tgt.IsLatest = src.IsLatest;
  
  merge into {environment}.{target_table} as TGT using (
  select * from (
  select date_format(date_add(to_date(string(lead(StartDate) over (PARTITION BY {id_column} ORDER BY StartDate)),'yyyyMMdd'),-1),'yyyyMMdd') as next, *
  from {environment}.{target_table}
    where Source = '{source}' 
    and country in {countries}
   ) where islatest = 0
 ) as SRC
 on 
 tgt.Source = src.Source
 and
 tgt.Source = '{source}'
 and tgt.Country in {countries} and tgt.Country=src.Country
 and {srcTgtJoinTarget}
 and tgt.StartDate = src.StartDate
 when matched then update set tgt.EndDate = src.next;
 UNCACHE TABLE staging_scd;
 
 merge into {environment}.{target_table} as TGT using (
  select *
  from {environment}.{target_table}
    where Source = '{source}' 
    and country in {countries} and islatest = 1
 ) as SRC
 on 
 tgt.Source = src.Source
 and
 tgt.Source = '{source}'
 and tgt.Country in {countries} and tgt.Country=src.Country
 and {srcTgtJoinTarget}
 and tgt.islatest=0
 when matched then update set {nonSCDColumns}