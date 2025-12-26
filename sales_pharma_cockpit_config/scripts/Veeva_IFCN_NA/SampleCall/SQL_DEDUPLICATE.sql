CREATE OR REPLACE TEMP VIEW dedup_samplecall AS
SELECT * FROM 
(SELECT
    Id AS SampleCallSrcId
    ,IsDeleted AS IsDeleted
    ,Name AS Name
    ,cast(null as STRING) AS CurrencyIsoCode
    ,CreatedDate AS CreatedDate
    ,CreatedById AS CreatedById
    ,LastModifiedDate AS LastModifiedDate
    ,LastModifiedById AS LastModifiedById
    ,SystemModstamp AS SystemModstamp
    ,LastActivityDate AS LastActivityDate
    ,Account_vod__c AS AccountSrcId
    ,Call_Date_vod__c AS CallDate
    ,Is_Parent_Call_vod__c AS IsParentCall
    ,Quantity_vod__c AS QuantityId
    ,Lot_vod__c AS LotId
    ,Call2_vod__c AS CallSrcId
    ,Product_vod__c AS ProductSrcId
    ,Manufacturer_vod__c AS ManufacturerId
    ,Delivery_Type_mjn__c AS DeliveryType
    ,Product_Cost__c AS ProductCost
    ,Cost_of_Sample__c AS CostofSample
    ,Cases_mjn__c AS Cases
    ,Retail_Units_mjn__c AS RetailUnitsmjn
    ,Retail_Price_mjn__c AS RetailPricemjn
    ,DATE_ID
    ,Source_Filename
    ,row_number() OVER (PARTITION BY Id, date_id ORDER BY date_inserted) as row_num
from land_samplecall)
WHERE row_num = 1