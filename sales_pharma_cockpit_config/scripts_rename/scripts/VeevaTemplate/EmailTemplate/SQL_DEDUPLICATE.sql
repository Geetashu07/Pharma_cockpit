create or replace temporary view dedup_emailtemplate AS
SELECT * FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as EmailTemplateSrcId,
RecordTypeId as RecordTypeIdEmailTemplate,
Name

FROM LAND_EmailTemplate ) as x
WHERE ROWNUM = 1