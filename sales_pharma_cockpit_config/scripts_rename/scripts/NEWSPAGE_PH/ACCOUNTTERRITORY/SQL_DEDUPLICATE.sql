CREATE OR REPLACE TEMP VIEW SALESMAN_dedup AS 
SELECT * 
FROM (
    SELECT 
        CompanyCode,
        PartnerCode,
        PartnerName,
        UPPER(SalesRepCode) AS SalesRepCode,
        SalesRepName,
        SalesRepType,
        SalesmanStatus,
        VanCode,
        WarehouseCode,
        BranchCode,
        UPPER(OldSalesRepCode) AS OldSalesRepCode,
        ManagerCode,
        ManagerName,
        ROW_NUMBER() OVER (PARTITION BY CompanyCode, UPPER(SalesRepCode), date_id_calc ORDER BY date_id_calc DESC, date_id_time DESC) AS rn,
        source_filename AS Source_Filename,
        date_id_calc AS date_id
    FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB01_SALESMAN)) q
WHERE rn = 1;

CREATE OR REPLACE TEMP VIEW MNGR_SLSMAN_CUSTOMER_dedup AS 
SELECT * 
FROM (
    SELECT 
        CompanyCode,
        PartnerCode,
        UPPER(SalesRepCode) AS SalesRepCode,
        SalesRepName,
        POSCode,
        POSDesc,
        ROW_NUMBER() OVER (PARTITION BY CompanyCode, UPPER(SalesRepCode), POSCode, date_id_calc ORDER BY date_id_calc DESC, date_id_time DESC) AS rn,
        source_filename AS Source_Filename,
        date_id_calc AS date_id
    FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time FROM LAND_RB01_MNGR_SLSMAN_CUSTOMER)) q
WHERE rn = 1;