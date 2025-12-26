create or replace temporary view staging_DIM_IMSHC_EVENT as select distinct
    EVENT_ID as CallId,
    EMPLOYEE_ID,
    EVENT_STATUS as CallStatus_LOV,
    cast(null as STRING) as CallStatus,
    cast(null as STRING) as Channel_LOV,
    cast(null as STRING) as Channel,
    EVENT_TYPE as EventType_LOV,
    cast(null as STRING) as EventType,
    EVENT_SUB_TYPE as EventSubType,
    ACTIVITY_TYPE as ActivityType,
    concat(CHANNEL," ",CALL_TYPE) as CallType_LOV,
    cast(null as STRING) as CallType,
    DETAILING_FLAG as CallDetailed,
    CALL_ACCOMPANIMENT as CallAccompanied,
    PURPOSE as Purpose,
    SIGNATURE as IsSigned,
    EVENT_WITH_ORDER as CallWithOrder,
    SAMPLING_FLAG as CallSampleTaken,
    SOURCEFILE    
from dedup_DIM_IMSHC_EVENT
where ROWNUM = 1