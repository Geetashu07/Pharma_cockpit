merge into $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory as tgt 
using staging_timeoff_last_visitkey_date as src
on 
    tgt.TOTId = src.TOTId and 
    tgt.source = 'Newspage_PH' and 
    tgt.Country = src.Country and 
    tgt.Country in $countries
when matched then update set
    TGT.TOTId = SRC.TOTId,
    TGT.TOTSrcId = SRC.TOTSrcId,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.TimeOffDate = SRC.TimeOffDate,
    TGT.TimeOffDateKey = SRC.TimeOffDateKey,
    TGT.Country = SRC.Country,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.ReasonCode = SRC.ReasonCode,
    TGT.ReasonDesc_LOV = SRC.ReasonDesc_LOV,
    TGT.TimeOffDesc = SRC.TimeOffDesc,
    TGT.HoursOff = SRC.HoursOff,
    TGT.TimeOffDuration = SRC.TimeOffDuration,
    TGT.Comment = SRC.Comment
when not matched then insert (
    TOTId,
    TOTSrcId,
    SalesRepId,
    SalesRepSrcId,
    TimeOffDate,
    TimeOffDateKey,
    Country,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    ReasonCode,
    ReasonDesc_LOV,
    TimeOffDesc,
    TimeOffDuration,
    HoursOff, 
    Comment,
    DQ,
    DQR)
values (
    SRC.TOTId,
    SRC.TOTSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.TimeOffDate,
    SRC.TimeOffDateKey,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.ReasonCode,
    SRC.ReasonDesc_LOV,
    SRC.TimeOffDesc,
    SRC.TimeOffDuration,
    SRC.HoursOff,
    SRC.Comment,
    null,
    null)
    ;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory AS TGT USING ( SELECT * FROM staging_timeoff_deleted) SRC
ON 
    tgt.TOTId = src.TOTId and 
    tgt.source = 'Newspage_PH' and 
    SRC.Country = TGT.Country and 
    tgt.Country in $countries
WHEN MATCHED THEN UPDATE SET
    TGT.isDeleted = True;

--find salesrepsrcid,timeoffdatekey pairs which has timeoffduration > 1
CREATE OR REPLACE TEMPORARY VIEW days_salesrep_higher_than_one_duration
AS
SELECT salesrepsrcid, timeoffdatekey 
  FROM $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory 
 WHERE source = 'Newspage_PH'
   AND country = 'IT'
GROUP BY salesrepsrcid, timeoffdatekey 
  HAVING sum(timeoffduration) > 1;

--find SAME salesrepsid, timeoffdatekey but take first occurences to update to full day absence
CREATE OR REPLACE TEMPORARY VIEW rows_to_update
AS
SELECT TOTId 
  FROM (
SELECT ROW_NUMBER() OVER (PARTITION BY a.SalesrepId, a.TimeOffDateKey ORDER BY a.SalesrepId, a.TimeOffDateKey, a.TotId ) rn
       , * 
  FROM $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory a
       INNER JOIN days_salesrep_higher_than_one_duration b
        ON a.salesrepsrcid = b.salesrepsrcid
       AND a.TimeOffDateKey = b.timeoffdatekey
  )q
WHERE rn = 1;

--find rest of the rows from previous query and delete them
CREATE OR REPLACE TEMPORARY VIEW rows_to_delete
AS
SELECT TOTId 
  FROM (
SELECT ROW_NUMBER() OVER (PARTITION BY a.SalesrepId, a.TimeOffDateKey  ORDER BY a.SalesrepId, a.TimeOffDateKey, a.TotId ) rn
       , * 
  FROM $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory a
       INNER JOIN days_salesrep_higher_than_one_duration b
        ON a.salesrepsrcid = b.salesrepsrcid
       AND a.TimeOffDateKey = b.timeoffdatekey
  )q
WHERE rn > 1;

--update correct rows to full day from rows_to_update
UPDATE $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory a
   SET a.TimeOffDuration = CAST(1 AS DECIMAL(18,8)) 
       , a.HoursOff = 1
  WHERE a.TotId IN (SELECT TOTId from rows_to_update);

--delete duplicated rows from rows_to_delete
DELETE FROM $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory a WHERE a.TotId IN (SELECT TOTId from rows_to_delete);