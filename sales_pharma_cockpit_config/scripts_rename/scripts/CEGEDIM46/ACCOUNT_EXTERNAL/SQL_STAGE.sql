CREATE OR REPLACE TEMP VIEW staging_rating AS 
SELECT concat_ws('_','Cegedim', COALESCE(trim(countrycode),'Unknown'), CUSTOMER_ID) AS AccountId
	  , CUSTOMER_ID AS AccountSrcId
       , CODE_TYPE AS MeasureName
       , CODE AS MeasureValue
       , REQUIRED_REPORTING
       , TENANT_ID
       , DESCRIPTION AS MeasureDescription
	  , countrycode AS country
       , month_id
       , date_id
	  , NULL AS CreatedDate
	  , 'Cegedim 46 File' AS Source
	  , CURRENT_TIMESTAMP() AS ETLDate
       , Source_Filename AS SourceFile
  FROM rating_deduplicate