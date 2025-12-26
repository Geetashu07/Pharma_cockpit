CREATE OR REPLACE TEMP VIEW staging_1 AS
SELECT *,
    sha1(CONCAT_WS('_', EventSpeakerSrcId, SalesRepSrcId, EntryName, AccountSrcId, ContractSrcId, EndTime, EventSrcId, ExternalID, SignatureDatetime, SignatureId, SpeakerName, SpeakerSrcId, StartTime, Attended3rdInternationalEvents, Attended3rdPartyLocalEcents, AttendedLocalEvents, NumberOfAttendedEvents, FairMarketValueRate, SpeakerFrequencyCheck, SpeakerMaxAvaibleTimeYTD, SpeakerUsedTimeYTD, VendorCode, LEFT(LastModifiedDate,10) )) AS hashKey,
    sha1(CONCAT_WS('_', EventSpeakerSrcId, SalesRepSrcId, EntryName, AccountSrcId, ContractSrcId, EndTime, EventSrcId, ExternalID, SignatureDatetime, SignatureId, SpeakerName, SpeakerSrcId, StartTime, Attended3rdInternationalEvents, Attended3rdPartyLocalEcents, AttendedLocalEvents, NumberOfAttendedEvents, FairMarketValueRate, SpeakerFrequencyCheck, SpeakerMaxAvaibleTimeYTD, SpeakerUsedTimeYTD, VendorCode) ) AS semanticHashKey
FROM dedup_eventspeaker;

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
t2.EventSpeakerSrcId,
concat('$source','_',t3.Country,'_',EventSpeakerSrcId) AS EventSpeakerId,
t2.SalesRepSrcId,
concat('$source','_',t3.Country,'_',t2.SalesRepSrcId) AS SalesRepId,
t2.IsDeleted,
t2.EntryName,
t2.CreatedDate,
t2.LastModifiedDate,
t2.SystemModstamp,
t2.AccountSrcId,
concat('$source','_',t3.Country,'_',AccountSrcId) AS AccountId,
t2.ContractSrcId,
concat('$source','_',t3.Country,'_',ContractSrcId) AS ContractId,
t2.EndTime,
t2.EventSrcId,
concat('$source','_',t3.Country,'_',t2.EventSrcId) AS EventId,
t2.ExternalID,
t2.SignatureDatetime,
t2.SignatureId,
t2.SpeakerName,
t2.SpeakerSrcId,
concat('$source','_',t3.Country,'_',SpeakerSrcId) AS SpeakerId,
t2.StartTime,
t2.Status,
t2.Credentials,
t2.Attended3rdInternationalEvents,
t2.Attended3rdPartyLocalEcents,
t2.AttendedLocalEvents,
t2.NumberOfAttendedEvents,
t2.FairMarketValueRate,
t2.SpeakerFrequencyCheck,
t2.OverallAttendance,
t2.IsRetired,
t2.SpeakerMaxAvaibleTimeYTD,
t2.SpeakerLevel,
t2.SpeakerUsedTimeYTD,
t2.VendorCode,
t3.Country,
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
LEFT JOIN mart.event t3
  ON t2.EventSrcId = t3.EventSrcId
  AND Source = '$source'
WHERE country in $countries;

--if the record is updated on same day, pick the latest version of record for that day
CREATE OR REPLACE TEMP VIEW staging_eventspeaker  AS
Select * from ( 
Select EventSpeakerSrcId, EventSpeakerId, SalesRepSrcId, SalesRepId, IsDeleted, EntryName, CreatedDate, LastModifiedDate, SystemModstamp, AccountSrcId, AccountId, ContractSrcId, ContractId, EndTime, EventSrcId, EventId, ExternalID, SignatureDatetime, SignatureId, SpeakerName, SpeakerSrcId, SpeakerId, StartTime, Status, Credentials, Attended3rdInternationalEvents, Attended3rdPartyLocalEcents, AttendedLocalEvents, NumberOfAttendedEvents, FairMarketValueRate, SpeakerFrequencyCheck, OverallAttendance, IsRetired, SpeakerMaxAvaibleTimeYTD, SpeakerLevel, SpeakerUsedTimeYTD, VendorCode, Country, Source, ETLDate, HashKey, semanticHashKey, DATE_ID, SourceFile, StartDate, EndDate, DQ, DQR, row_number() OVER (PARTITION BY EventSpeakerId ORDER BY LastmodifiedDate desc) as row_num
from staging_2) a where row_num = 1