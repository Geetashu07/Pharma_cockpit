CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_CUSTOMER AS
SELECT * FROM (
  SELECT
        CompanyCode,
        '$source' As Source,
        CustomerCode,    
        CustomerDesc,
        TelephoneNumber,
        PoC,
        Address,
        PostalCode,
        City,
        SubArea,
        Area,
        AreaGroup,
        CountryCode,
        CountryDesc,
        CustomerStatus,
        AccHierLevel1,
        AccHierLevel1Desc,
        CustomerCreationDate,
        HQDefine1,
        HQDefine2,
        HQDefine3,
        HQDefine4,
        HQDefine5,
        'false' As IsDeleted,
        Source_Filename,
        date_id_calc AS date_id,
        ROW_NUMBER() OVER (PARTITION BY (CompanyCode, CustomerCode) ORDER BY date_id_calc DESC, date_id_time DESC, CustomerCode) as ROWNUM
    FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc, RTRIM('.txt',RIGHT(Source_Filename, 10)) AS date_id_time  FROM LAND_RB01_CUSTOMER)) AS src
WHERE ROWNUM = 1