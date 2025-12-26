create or replace temporary view IQVIA46_dim_imshc_3d AS 
select 
  ID_3D_KEY,
  CATEGORY_CODE,
  PLACEMENT_CODE,
  source_filename as SourceFile,
  left(right(source_filename,21),6) as month_id,
  left(right(source_filename,21),8) as date_id,
  left(right(source_filename,21),14) as date_inserted
from land_3D_DIM
where ID_3D_KEY != 'ID_3D'
