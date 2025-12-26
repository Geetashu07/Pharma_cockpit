create or replace temporary view staging_DIM_IMSHC_EVENT_DETAIL as select distinct
    concat('Cegedim_',EVENT_DETAIL_KEY) as DetailingId,
    EVENT_DETAIL_KEY as DetailingSrcId,
    TENANT_ID as TenantId,
    concat('Cegedim_',EVENT_DETAIL_KEY) as PresentationId,
    EVENT_DETAIL_KEY as PresentationSrcId,
    coalesce(PRESENTATION_NAME, 'QUICK DETAILING') as PresentationName,
    SOURCEFILE as SourceFile,
    False as IsDeleted,
    null as Description,
    null as VaultDocId,
    null as PresentationType,
    null as Status,
    null as	EndDate,
    null as	StartDate

from dedup_DIM_IMSHC_EVENT_DETAIL
where ROWNUM = 1