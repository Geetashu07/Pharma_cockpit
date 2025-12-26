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
       , ROW_NUMBER() OVER (PARTITION BY SalesRepCode ORDER BY date_id_calc DESC) AS rn
       , date_id_calc AS date_id
       , Source_Filename
  FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM Land_EMPLOYEE)
) q
 WHERE rn = 1;


CREATE OR REPLACE TEMP VIEW dedup_salesterritory_dim 
AS
SELECT * FROM(
      SELECT
			CompanyCode
			, TreeId
			, NodeId
			, LevelNo
			, PnodeId
			, NodeDesc
			, SalesOfficeCd
			, CreateDate
			, POSCode
            , date_id_calc AS date_id
            , Source_Filename
            , ROW_NUMBER() OVER (PARTITION BY POSCode ORDER BY date_id_calc DESC) rn
      FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB02_GEOTREE)
) q
WHERE rn = 1
AND POSCode IS NOT NULL;


CREATE OR REPLACE TEMP VIEW dedup_userterritory_dim 
AS
SELECT * FROM(
SELECT CompanyCode
       , PartnerCode
       , POSCode
       , POSDesc
       , BusinessName
       , Address
       , City
       , District
       , Country
       , POSStatus
       , VATCode
       , Telephone
       , POSCreationDate
       , NeighborhoodName
       , GovName
       , State
       , DistributorChannel
       , POSType
       , SalesRepCode
       , SalesRepType
       , VisitCycleCode
       , SalesRepStatus
       , VisionStoreFlag
       , SalesRepName
       , KeyAccRegGroup
       , KeyAccCode
       , KeyAccDesc
       , OldPOSCode
       , Latitude
       , Longitude
       , UserDefine1
       , UserDefine2
       , UserDefine3
       , UserDefine4
       , UserDefine5
       , HQDefine1
       , HQDefine2
       , HQDefine3
       , HQDefine4
       , HQDefine5
       , Geography
       , PostalCode
       , VillageCode
       , Attribute1
       , Attribute2
       , Attribute3
       , Attribute4
       , MSLCode
       , MSLDesc
       , ROW_NUMBER() OVER (PARTITION BY POSCode ORDER BY date_id_calc DESC) rn
FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM Land_PARTNERPOS)
) q
WHERE rn = 1;