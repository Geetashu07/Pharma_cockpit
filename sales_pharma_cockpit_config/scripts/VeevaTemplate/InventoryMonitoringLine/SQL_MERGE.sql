CREATE OR REPLACE TEMP VIEW stage_distaudit AS
SELECT 
CONCAT('Veeva_', A.countryCode, '_', IM.InventoryMonitoringSrcId, IML.Product) AS DistAuditId,
CONCAT(IM.InventoryMonitoringSrcId, IML.Product) AS DistAuditSrcId,
--poor ref integreity here because lot of nulls in assortment column
--high correlation with null call id's where assortment is null
IM.InventoryMonitoringSrcId,
IM.AssortmentSrcId,
A.CountryCode AS Country,
"Veeva" AS Source,
IM.sourceFile AS SourceFile,
IML.isDeleted,
IM.CreatedDate,
IML.FacingsSimple,
date_format(cast(IM.InventoryMonitoringDate  as TIMESTAMP), 'yyyyMMdd')AS ActivityDateKey,
IML.LastModifiedDate,
CURRENT_TIMESTAMP() AS ETLDate,
concat("Veeva_",A.CountryCode,"_", IM.CallSrcId) AS CallId,
IM.CallSrcId AS CallSrcId,
concat("Veeva_",A.CountryCode,"_", IM.Account) AS ExecAccountId,
IM.Account AS ExecAccountSrcId,
concat("Veeva_",A.CountryCode,"_", IML.Product) AS ExecProductID,
IML.Product AS ExecProductSrcID,
NULL AS startDate,
NULL AS endDate,
concat("Veeva_",A.CountryCode,"_", IML.CreatedById) AS SalesRepID, -- workaround in case of null CallSrcId
IML.CreatedById as SalesRepSrcId, -- SalesRepSrcId is empty at IML
coalesce(c.SalesTerritoryId, uter.SalesTerritoryId) AS SalesTerritoryId, -- take SalesTerritoryId from Call, when call is unavailable then take from userterritory 
coalesce(c.SalesTerritorySrcId, uter.SalesTerritorySrcId) AS SalesTerritorySrcId,
NULL AS PictureTaken,
NULL AS ReasonDesc,
1 AS IsAudited , 
CASE WHEN IML.Distribution =true THEN 1
     WHEN IML.Distribution =false THEN 0
     ELSE NULL END AS InStock , 
NULL AS UnitsInStock , 
A.ExternalID, --not merged into target, added to make it easier to check logic of case statements below
CASE WHEN A.ExternalID LIKE '%OM%' AND A.ExternalID LIKE '%IM%' THEN -1 --cannot determine correct output
     WHEN A.ExternalID LIKE '%OM%' THEN 0 -- not msl item
     WHEN A.ExternalID LIKE '%IM%' AND p.ProductDisplayName not like '%ES MSL%' THEN 1 --msl item 
     WHEN A.ExternalID IS NULL THEN NULL --null in external id
     ELSE -1 --doesnt fit any of above, cannot determine output
     END AS IsMSL,
CASE  WHEN A.ExternalID LIKE '%IM%'  AND p.ProductDisplayName not like '%ES MSL%' AND IML.Distribution =true THEN 1
    ELSE 0 END AS MSLInStock,
NULL AS  MSLUnitsInStock , 
NULL AS  IsNPD , 
NULL AS  NPDAvailOnShelf , 
NULL AS  NPDOrdered , 
NULL AS  NPDDetailed , 
NULL AS  NPDInStock , 
NULL AS  NPDUnitsInStock , 
NULL AS DQ , 
NULL AS DQR
FROM staging_InventoryMonitoringLine IML
LEFT JOIN staging_InventoryMonitoring IM ON IML.InventoryMonitoringSrcId = IM.InventoryMonitoringSrcId
LEFT JOIN staging_Assortment A ON IM.AssortmentSrcId = A.AssortmentSrcId AND A.CountryCode in $countries
LEFT JOIN (SELECT  DISTINCT Callid, CallSrcId, country, SalesTerritoryId, SalesTerritorySrcId
                    FROM $environment.sales_pharma_cockpit_gold.mart_call 
      WHERE country in $countries and source = 'Veeva'
      ) AS c
      ON IM.CallSrcId = c.callsrcid

LEFT JOIN  $environment.sales_pharma_cockpit_gold.mart_userterritory_2 uter 
      ON uter.SalesRepSrcId = IML.CreatedById
      AND uter.country in $countries
      AND uter.source = '$source'
      AND date_format(cast(IM.InventoryMonitoringDate  as TIMESTAMP), 'yyyyMMdd')>=uter.StartDate
      AND date_format(cast(IM.InventoryMonitoringDate  as TIMESTAMP), 'yyyyMMdd')<=uter.EndDate
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_execproduct p
    ON IML.Product = p.ExecProductSrcId
    AND p.country in $countries
    AND p.source = '$source'
WHERE 
    A.CountryCode is not null
;
--when making the join with userterritory above there are a few cases where a salesrep is assigned to multiple
--territories at the same time. 
--This group by will resolve for that issue along, taking the earliest territroy alphabetically.

CREATE OR REPLACE TEMP VIEW merge_distaudit AS
SELECT *
FROM 
(SELECT *, ROW_NUMBER() OVER (PARTITION BY DistAuditId ORDER BY LastModifiedDate DESC, SalesTerritoryId ASC,ETLDate DESC )  AS RN
FROM stage_distaudit)
WHERE RN=1

;
--The above table doesnt show all products associated with a detailing activity
--There is a table assortmentline that shows for a given assortmentid (associated with single call)
--there are a list of products that should be detailed.
--The view below collects all products that should be detailed with every detailing activity.
--This table is preparing some fake data so that the missing products can be merged with the  captured ones.
CREATE OR REPLACE TEMP VIEW all_products AS
SELECT * FROM (
SELECT 
--Column comes from t1 unless specified otherwise
CONCAT('Veeva_', t1.country, '_', t1.InventoryMonitoringSrcId, t2.Product) AS DistAuditId,
CONCAT(t1.InventoryMonitoringSrcId, t2.Product) AS DistAuditSrcId,
InventoryMonitoringSrcId,
t1.AssortmentSrcId,
country, 
t1.source,
t1.SourceFile,
t1.isDeleted,
t1.createdDate,
0 AS FacingSimple,
ActivityDateKey,
t1.LastModifiedDate,
t1.ETLDate,
CallId,
CallSrcId,
ExecAccountId,
ExecAccountSrcId,
CONCAT('Veeva_', country, '_', t2.Product) AS execProductId,
t2.Product AS execProductSrcID,
startDate,
endDate,
SalesRepID,
SalesRepSrcId,
SalesTerritoryId,
SalesTerritorySrcId,
PictureTaken,
ReasonDesc,
1 AS isAudited,
0 AS InStock,
UnitsInStock,
t1.ExternalId,
IsMSL,
0 AS MSLInStock,
MSLUnitsInStock , 
IsNPD , 
NPDAvailOnShelf , 
NPDOrdered , 
NPDDetailed , 
NPDInStock , 
NPDUnitsInStock , 
DQ , 
DQR,
ROW_NUMBER() OVER (PARTITION BY CONCAT('Veeva_', t1.country, '_', t1.InventoryMonitoringSrcId, t2.Product) ORDER BY t1.LastModifiedDate DESC)  AS RN
FROM merge_distaudit t1
LEFT JOIN staging_assortmentline t2
ON t1.AssortmentSrcID =t2.AssortmentSrcId
WHERE t2.Product IS NOT NULL )
WHERE RN =1;

CREATE OR REPLACE TEMP VIEW all_products_new_lines AS
select a.* 
from all_products a
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_distributionaudit da
ON a.source = da.source 
and a.country = da.country  
and a.DistAuditId = da.DistAuditId
WHERE da.DistAuditId is null;

--Using the all products view make an anti join with the staged distribution audit table.
--This resulting view will show, for a given intentoryMonitroingLineId, the products that
--are not already contained in the above view. By unioning the two we will have the correct
--list of all products that should be detailed on a call.
CREATE OR REPLACE TEMP VIEW missing_products AS
SELECT t1.* 
FROM all_products_new_lines t1
ANTI JOIN merge_distaudit t2
ON t1.InventoryMonitoringSrcId = t2.InventoryMonitoringSrcId
AND t1.ExecProductId = t2.execProductId

;

CREATE OR REPLACE TEMP VIEW merge_final 
AS 
SELECT * FROM merge_distaudit
WHERE country is not null
UNION ALL
SELECT * FROM missing_products
;

MERGE INTO $environment.sales_pharma_cockpit_gold.mart_distributionAudit AS TRG
USING merge_final AS SRC 
ON TRG.DistAuditId = SRC.DistAuditId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
DistAuditId = SRC.DistAuditId,
DistAuditSrcId = SRC.DistAuditSrcId,
Country = SRC.Country,
Source = SRC.Source,
SourceFile = SRC.SourceFile,
isDeleted = SRC.isDeleted,
CreatedDate = SRC.CreatedDate,
ActivityDateKey = SRC.ActivityDateKey,
LastModifiedDate = SRC.LastModifiedDate,
ETLDate = SRC.ETLDate,
CallId = SRC.CallId,
CallSrcId = SRC.CallSrcId,
ExecAccountId = SRC.ExecAccountId,
ExecAccountSrcId = SRC.ExecAccountSrcId,
ExecProductID = SRC.ExecProductID,
ExecProductSrcID = SRC.ExecProductSrcID,
startDate = SRC.startDate,
endDate = SRC.endDate,
SalesRepID = SRC.SalesRepID,
SalesRepSrcId = SRC.SalesRepSrcId,
SalesTerritoryId = SRC.SalesTerritoryId,
SalesTerritorySrcId = SRC.SalesTerritorySrcId,
PictureTaken = SRC.PictureTaken,
FacingsSimple = SRC.FacingsSimple,
ReasonDesc = SRC.ReasonDesc,
IsAudited = SRC.IsAudited,
InStock = SRC.InStock,
UnitsInStock = SRC.UnitsInStock,
IsMSL = SRC.IsMSL,
MSLInStock = SRC.MSLInStock,
MSLUnitsInStock = SRC.MSLUnitsInStock,
IsNPD = SRC.IsNPD,
NPDAvailOnShelf = SRC.NPDAvailOnShelf,
NPDOrdered = SRC.NPDOrdered,
NPDDetailed = SRC.NPDDetailed,
NPDInStock = SRC.NPDInStock,
NPDUnitsInStock = SRC.NPDUnitsInStock,
DQ = SRC.DQ,
DQR = SRC.DQR
WHEN NOT MATCHED
THEN INSERT 
(
DistAuditId,
DistAuditSrcId,
Country,
Source,
SourceFile,
isDeleted,
CreatedDate,
ActivityDateKey,
LastModifiedDate,
ETLDate,
CallId,
CallSrcId,
ExecAccountId,
ExecAccountSrcId,
ExecProductID,
ExecProductSrcID,
startDate,
endDate,
SalesRepID,
SalesRepSrcId,
SalesTerritoryId,
SalesTerritorySrcId,
PictureTaken,
FacingsSimple,
ReasonDesc,
IsAudited,
InStock,
UnitsInStock,
IsMSL,
MSLInStock,
MSLUnitsInStock,
IsNPD,
NPDAvailOnShelf,
NPDOrdered,
NPDDetailed,
NPDInStock,
NPDUnitsInStock,
DQ,
DQR
)
VALUES
(
    DistAuditId,
DistAuditSrcId,
Country,
Source,
SourceFile,
isDeleted,
CreatedDate,
ActivityDateKey,
LastModifiedDate,
ETLDate,
CallId,
CallSrcId,
ExecAccountId,
ExecAccountSrcId,
ExecProductID,
ExecProductSrcID,
startDate,
endDate,
SalesRepID,
SalesRepSrcId,
SalesTerritoryId,
SalesTerritorySrcId,
PictureTaken,
FacingsSimple,
ReasonDesc,
IsAudited,
InStock,
UnitsInStock,
IsMSL,
MSLInStock,
MSLUnitsInStock,
IsNPD,
NPDAvailOnShelf,
NPDOrdered,
NPDDetailed,
NPDInStock,
NPDUnitsInStock,
DQ,
DQR
)