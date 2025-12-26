create or replace temporary view IQVIA46_survey_dim AS 
select 
  SURVEY_ID,
  TENANT_ID,
  SURVEY_NAME,
  START_DATE,
  END_DATE,
  EXTERNAL_ID,
  STATUS,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_SURVEY_DIM
where CAST(SURVEY_ID AS STRING) != 'SURVEY_ID'

