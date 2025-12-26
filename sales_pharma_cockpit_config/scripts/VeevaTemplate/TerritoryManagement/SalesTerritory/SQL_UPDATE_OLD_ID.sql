CREATE OR REPLACE TEMP VIEW collect_id AS
SELECT 
Id AS src_2, 
Territory1Id__c AS src_1,
'main' as territory,
date_id
FROM LAND_SalesTerritory2
UNION ALL
SELECT
ParentTerritory2Id AS src_2,
ParentTerritory1Id__c AS src_1,
'parent' as territory,
date_id
FROM LAND_SalesTerritory2

;
--some source systems are changing tm1 to tm2 mappings over time, take the first mapping source provided
CREATE OR REPLACE TEMP VIEW update_id AS
SELECT * FROM (
SELECT *, ROW_NUMBER() OVER (PARTITION BY src_1 ORDER BY territory ASC, date_id ASC) AS RN
FROM collect_id
) 
WHERE RN=1

;
--update old salesterritory id's
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2 AS TGT
USING update_id AS SRC
ON TGT.SalesTerritorySrcId=SRC.src_1 AND TGT.Source='$source' AND TGT.Country in $countries
WHEN MATCHED THEN UPDATE SET
TGT.SalesTerritorySrcId = SRC.src_2,
TGT.SalesTerritoryId = concat_ws("_",'$source',TGT.country,SRC.src_2)

;
--update old paren territory id's
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2 AS TGT
USING update_id AS SRC
ON TGT.ParentTerritoryId=SRC.src_1 AND TGT.Source='$source' AND TGT.Country in $countries
WHEN MATCHED THEN UPDATE SET
TGT.ParentTerritoryId = SRC.src_2


;
--update old user territory id's
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_UserTerritoryHistory_2 AS TGT
USING update_id AS SRC
ON TGT.SalesTerritorySrcId=SRC.src_1 AND TGT.Source='$source' AND TGT.Country in $countries
WHEN MATCHED THEN UPDATE SET
TGT.SalesTerritorySrcId = SRC.src_2,
TGT.SalesTerritoryId = concat_ws("_",'$source',TGT.country,SRC.src_2)

;
--update old user territory id's
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_AccountTerritoryHistory_2 AS TGT
USING update_id AS SRC
ON TGT.SalesTerritorySrcId=SRC.src_1 AND TGT.Source='$source' AND TGT.Country in $countries
WHEN MATCHED THEN UPDATE SET
TGT.SalesTerritorySrcId = SRC.src_2,
TGT.SalesTerritoryId = concat_ws("_",'$source',TGT.country,SRC.src_2)