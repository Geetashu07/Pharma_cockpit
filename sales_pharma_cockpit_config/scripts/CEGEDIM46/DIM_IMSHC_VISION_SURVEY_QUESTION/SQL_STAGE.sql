create or replace temporary view staging_DIM_IMSHC_VISION_SURVEY_QUESTION as select distinct
	SURVEY_QUESTION_KEY as ResponseSrcId,
	SURVEY_KEY as ScorecardSrcId,
	SURVEY_SEQUENCE as QuestionSequence,
	QUESTION_TEXT as Question,
	QUESTION_CLASS_TYPE as QuestionClass,
	VISION_CATEGORY as VisionCategory,
	VISION_CATEGORY_SORT as VisionCategorySort,
	VISION_TYPE as VisionType,
	VISION_TYPE_SORT as VisionTypeSort,
	RESPONSE_TEXT as Response,
	RESPONSE_WEIGHT as ResponseWeight,
	concat('Cegedim_',PRODUCT_KEY) as ExecProductId,
	PRODUCT_KEY as ExecProductSrcId,	
	SOURCEFILE
from dedup_DIM_IMSHC_VISION_SURVEY_QUESTION
where ROWNUM = 1