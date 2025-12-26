CREATE OR REPLACE TEMPORARY VIEW DEDUP_SURVEY_DIM AS
SELECT
    SURVEY_ID,
    TENANT_ID,
    SURVEY_NAME,
    START_DATE,
    END_DATE,
    EXTERNAL_ID,
    STATUS,
    SOURCEFILE
FROM
(select 
    row_number() OVER (
        PARTITION BY (
            SURVEY_ID,
            TENANT_ID,
            SURVEY_NAME,
            START_DATE,
            END_DATE,
            EXTERNAL_ID,
            STATUS) 
        ORDER BY (
            DATE_ID,
            DATE_INSERTED
        ) DESC) as ROWNUM,
    SURVEY_ID,
    TENANT_ID,
    SURVEY_NAME,
    START_DATE,
    END_DATE,
    EXTERNAL_ID,
    STATUS,
    SOURCEFILE
 FROM
IQVIA46_survey_dim) 
WHERE ROWNUM = 1