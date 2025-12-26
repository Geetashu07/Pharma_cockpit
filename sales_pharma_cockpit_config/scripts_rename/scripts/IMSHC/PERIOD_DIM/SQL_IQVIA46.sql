create or replace temporary view IQVIA46_PERIOD_DIM AS 
select 
    PERIOD_ID,
    DESCRIPTION,
    START_DATE,
    END_DATE,
    MONTH_COUNT,
    --CURRENT_PERIOD_IND,
   --RECENT_12M_CYCLE_IND,
    PERIOD_TYPE,
    STATUS,
    ALLOW_RATINGS_EDIT,
    ALLOW_SALES_PLAN_EDIT,
    EXTERNAL_ID_1,
    TENANT_ID,
    PRE_CYCLE_DATE,
    GRACE_PERIOD_END,
    COMMENTS,
    source_filename as SourceFile,
    left(right(source_filename,21),6) as month_id,
    left(right(source_filename,21),8) as date_id, 
    left(right(source_filename,21),14) as date_inserted
from land_PERIOD_DIM

