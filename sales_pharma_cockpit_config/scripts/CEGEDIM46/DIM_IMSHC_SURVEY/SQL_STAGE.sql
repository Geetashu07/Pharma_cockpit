create or replace temporary view staging_DIM_IMSHC_SURVEY as select distinct
	SURVEY_KEY as ScorecardSrcId,
	SURVEY_NAME as ScorecardName,
	SURVEY_START_DATE as ScorecardStartDate,
	SURVEY_END_DATE as ScorecardEndDate,
	null as ScorecardType,
	SURVEY_EXTERNAL_ID as ExternalId,
	SURVEY_STATUS as ScorecardStatus 
from dedup_DIM_IMSHC_SURVEY
where ROWNUM = 1