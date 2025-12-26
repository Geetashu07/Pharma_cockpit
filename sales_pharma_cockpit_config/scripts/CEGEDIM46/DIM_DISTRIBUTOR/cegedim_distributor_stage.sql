CREATE OR REPLACE TEMPORARY VIEW staging_distributor AS    
SELECT
DISTRIBUTOR_ID
, TENANT_ID
, DISTRIBUTOR
, CASE WHEN STATUS = 'ACTV' THEN CAST('true' AS boolean) ELSE CAST('false' AS boolean) END AS STATUS
, EXTERNAL_ID_1
, CUSTOMER_ID
, CASE WHEN COUNTRY = 'UK' THEN 'GB' ELSE COUNTRY END AS COUNTRY
, month_id
, date_id
, Source_Filename
, CURRENT_TIMESTAMP() AS ETLDate
, CAST("Cegedim 46 File" AS STRING) AS Source
FROM dedup_distributor;


CREATE OR REPLACE TEMPORARY VIEW countriesPresentLoad AS
select countrycode AS Country from $environment.sales_pharma_cockpit_gold.mart_country where countrycode in $countries;

CREATE OR REPLACE TEMPORARY VIEW merge_final AS
SELECT 
CONCAT('Cegedim_', country, '_', DISTRIBUTOR_ID) AS DISTRIBUTOR_ID
, DISTRIBUTOR_ID AS DISTRIBUTOR_ID_SRC
, TENANT_ID
, DISTRIBUTOR
, STATUS
, EXTERNAL_ID_1
, CUSTOMER_ID
, country
, month_id
, date_id
, Source_Filename
, CURRENT_TIMESTAMP() AS ETLDate
, CAST("Cegedim 46 File" AS STRING) AS Source
  FROM staging_distributor st

    
    