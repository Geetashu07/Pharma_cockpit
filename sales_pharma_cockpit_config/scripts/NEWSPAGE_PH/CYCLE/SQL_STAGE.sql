CREATE OR REPLACE TEMPORARY VIEW staging_cycle AS    
SELECT
CONCAT('Newspage_PH_', CompanyCode, '_', CyclePlanCd) AS  CycleId
, CyclePlanCd AS CycleSrcId
, EndDate
, StartDate
, CompanyCode AS Country
, 'Newspage_PH' AS Source

, NULL AS Channel     -- missing can we hardcode as pharmacy? 2023-04-11 Monika call
, 'Pharmacy' AS Channel_LOV -- missing can we hardcode as pharmacy? 2023-04-11 Monika call
, current_timestamp() AS CreatedDate
, CyclePlanDesc AS CycleDescription

, COALESCE(RouteType, 'O') as RouteType

, CONCAT_WS(' ', CyclePlanDesc, COALESCE(RouteType, 'O')) AS CycleName   -- what should be here?  2023-04-11 Monika call
, NULL AS ExternalId  -- probably can be nulled 2023-04-11 Monika call
, NULL AS OverReachedThreshold --values only in veeva (QA) 2023-04-11 Monika call

, NULL AS Status      -- to be confirmed if can be received or should we calculate based on start/end date 2023-04-11 Monika call
, 'Active' AS Status_LOV  -- to be confirmed if can be received or should we calculate based on start/end date 2023-04-11 Monika call

, NULL AS UnderReachedThreshold --values only in veeva (QA) 2023-04-11 Monika call 

, current_timestamp() AS ETLDate
, 0 AS IsDeleted -- harcoded as zero?
, NULL AS EditedByApp    -- its app's logic
, current_timestamp() AS LastModifiedDate
, source_filename AS SourceFile
, NULL AS DQ
, NULL AS DQR
FROM dedup_RB01_CYCLEPLAN;