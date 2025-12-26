CREATE OR REPLACE TEMP VIEW rating_deduplicate AS
SELECT * 
  FROM (
        SELECT CUSTOMER_ID
               , a.CODE_TYPE
               , a.CODE
               , a.REQUIRED_REPORTING
               , a.TENANT_ID
               , a.DESCRIPTION
			   , b.countrycode
               , a.month_id
               , a.date_id
               , a.Source_Filename
               , ROW_NUMBER() OVER (PARTITION BY a.customer_id, a.code_type, a.date_id ORDER BY a.Source_Filename DESC) rn 
          FROM LAND_RATING a
		       INNER JOIN mart.country b
			              ON a.TENANT_ID = b.ManagementEntity
       ) q
  WHERE rn = 1