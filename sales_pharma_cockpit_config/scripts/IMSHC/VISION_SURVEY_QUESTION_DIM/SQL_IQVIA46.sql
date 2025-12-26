create or replace temporary view IQVIA46_vision_survey_question_dim AS 
select 
  SURVEY_QUESTION_ID,
  TENANT_ID,
  SURVEY_ID,
  SEQUENCE,
  QUESTION_TEXT,
  QUESTION_CLASS_TYPE,
  VISION_CATEGORY,
  VISION_CATEGORY_SORT,
  VISION_TYPE,
  VISION_TYPE_SORT,
  RESPONSE_TEXT,
  RESPONSE_WEIGHT,
  SURVEY_EXTERNAL_ID,
  PRODUCT_ID,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_VISION_SURVEY_QUESTION_DIM
where SURVEY_QUESTION_ID != 'SURVEY_QUESTION_ID'

