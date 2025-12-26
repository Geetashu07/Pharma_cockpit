create or replace temporary view staging_DIM_IMSHC_3D as select distinct
    ID_3D_KEY as 3DId,
    CATEGORY_CODE as CategoryCode,
    PLACEMENT_CODE as PlacementCode    
from dedup_DIM_IMSHC_3D
where ROWNUM = 1
;
CACHE TABLE staging_DIM_IMSHC_3D
