CREATE OR REPLACE TEMPORARY VIEW dedup_distributor 
AS
SELECT * FROM (
SELECT * 
       , ROW_NUMBER() OVER (PARTITION BY Distributorid ORDER BY Distributorid) rn
  FROM LAND_Distributor
)
WHERE rn = 1
