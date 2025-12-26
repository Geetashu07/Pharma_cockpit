create or replace temporary view dedup_profile AS
SELECT * FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Id as ProfileSrcId,
Name

FROM LAND_PROFILE ) as x
WHERE ROWNUM = 1