CREATE OR REPLACE TEMP VIEW dedup_salesforce_dim AS
SELECT * FROM (
      SELECT
      ALIGNMENT_ID,
      TEAM_ID,
      EMPLOYEE_ID,
      ALIGNMENT_NAME,
      EXTERNAL_ID_1,
      STATUS,
      MANAGER_ALIGNMENT_ID,
      FILE_TENANT_ID,
      REPORT_LEVEL,
      ROLE,
      DISPLAY_NAME,
      TEAM_NAME,
      REGION_ID,
      '$source' AS source,
      CASE WHEN '$source' = 'Cegedim 46 File' THEN 'Cegedim' ELSE '$source' END AS source_short,
      date_id,
      Source_Filename, ROW_NUMBER() OVER (PARTITION BY alignment_id, date_id ORDER BY Source_Filename DESC) AS row_n
      FROM Land_SALESFORCE_DIM
)
WHERE row_n = 1