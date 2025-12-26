create or replace temporary view IQVIA46_event_dim AS 
select 
    EVENT_ID,
    5000||REGEXP_EXTRACT(source_filename, 'EVENT_DIM_5000(\\d+)', 1) as tenant_id,
    CHANNEL,
    EVENT_TYPE,
    EVENT_SUB_TYPE,
    ACTIVITY_TYPE,
    CALL_TYPE,
    CALL_ACCOMPANIMENT,
    PURPOSE,
    SIGNATURE,
    EVENT_STATUS,
    source_filename as SourceFile,
    left(right(source_filename,21),6) as month_id,
    left(right(source_filename,21),8) as date_id,
    left(right(source_filename,21),14) as date_inserted
from land_EVENT_DIM
where EVENT_ID != 'EVENT_ID'

