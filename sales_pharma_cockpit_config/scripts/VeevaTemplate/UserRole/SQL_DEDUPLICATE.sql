create or replace temporary view dedup_userrole AS
SELECT * FROM (
SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,

Id as UserRoleSrcId,
Name as Name

	
FROM LAND_UserRole ) as x 
WHERE ROWNUM=1