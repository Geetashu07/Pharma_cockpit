

--
-- Insert old data from processed that does not exist in new data
--
CREATE OR REPLACE TEMPORARY VIEW NEW_DIM_EVENT_DETAIL AS

SELECT
XREF_FACT_DIM_KEY as EVENT_DETAIL_KEY,
TENANT_ID,
PRESENTATION_NAME,
SOURCEFILE
from DEDUP_event_detail_dim 
;

-- SELECT
--  a.EVENT_DETAIL_KEY
-- ,a.TENANT_ID
-- ,a.PRESENTATION_NAME
-- FROM $environment_imshc_processed_delta.dim_imshc_event_detail a,
--   (
--   SELECT distinct TENANT_ID
--   FROM DEDUP_event_detail_dim
--   ) c
-- WHERE a.TENANT_ID = c.TENANT_ID
-- AND a.EVENT_DETAIL_KEY not in
--   (
--   SELECT b.XREF_FACT_DIM_KEY
--   FROM DEDUP_event_detail_dim b
--   )

-- --
-- -- Insert merged data to processed by overwriting partition
-- --

CREATE OR REPLACE TEMPORARY VIEW IMSHC_HIVE_EVENT_DETAIL_DIM AS
SELECT
 EVENT_DETAIL_KEY
,cast(TENANT_ID as int) as TENANT_ID
,PRESENTATION_NAME
,cast(TENANT_ID as int) TENANT_KEY
,SOURCEFILE
FROM NEW_DIM_EVENT_DETAIL
