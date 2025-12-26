CREATE OR REPLACE TEMP VIEW EMPLOYEE_dedup 
AS 
SELECT * FROM (
SELECT CompanyCode
       , PartnerCode
       , PartnerName
       , SalesRepCode
       , SalesRepName
       , SalesRepType
       , SalesmanStatus
       , VanCode
       , WarehouseCode
       , BranchCode
       , OldSalesRepCode
       , ROW_NUMBER() OVER (PARTITION BY SalesRepCode, date_id_calc ORDER BY Source_Filename DESC) AS rn
       , date_id_calc AS date_id
       , Source_Filename
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM Land_EMPLOYEE)
) q
 WHERE rn = 1;