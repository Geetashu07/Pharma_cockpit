CREATE OR REPLACE TABLE $environment.sales_pharma_cockpit_gold.DEDUP_DIM_IMSHC_3D AS
SELECT
    ID_3D_KEY,
    CATEGORY_CODE,
    PLACEMENT_CODE,
    SOURCEFILE
FROM
(select 
    row_number() OVER (
        PARTITION BY (
            ID_3D_KEY,
            CATEGORY_CODE,
            PLACEMENT_CODE) 
        ORDER BY (
            DATE_INSERTED,
            SOURCEFILE
        ) DESC) as ROWNUM,
    ID_3D_KEY,
    CATEGORY_CODE,
    PLACEMENT_CODE,
    SOURCEFILE
 FROM
  IQVIA46_dim_imshc_3d) 
WHERE ROWNUM = 1