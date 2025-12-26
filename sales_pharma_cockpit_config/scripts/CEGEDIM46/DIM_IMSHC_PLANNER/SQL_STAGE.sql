create or replace temporary view staging_DIM_IMSHC_PLANNER as
select distinct
    concat('Cegedim_',PLANNER_KEY) as TOTId,
    PLANNER_KEY as TOTSrcId,
    ACTIVITY_TYPE as ReasonCode,
    ACTIVITY_DESCRIPTION as ReasonDesc
from dedup_DIM_IMSHC_PLANNER
where rownum =1