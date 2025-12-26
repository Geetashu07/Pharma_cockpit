CREATE OR REPLACE TEMP VIEW staging_1 AS
SELECT 
sha1(concat_ws(SampleCallSrcId, IsDeleted, CreatedById, SystemModstamp, AccountSrcId, CallDate, IsParentCall, QuantityId, LotId, CallSrcId, ProductSrcId, ManufacturerId, DeliveryType, ProductCost, CostofSample, Cases, RetailUnitsmjn, RetailPricemjn, LEFT(LastModifiedDate,10))) as hashkey
,SampleCallSrcId
,IsDeleted
,Name
,CurrencyIsoCode
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,SystemModstamp
,LastActivityDate
,AccountSrcId
,CallDate
,IsParentCall
,QuantityId
,LotId
,CallSrcId
,ProductSrcId
,ManufacturerId
,DeliveryType
,ProductCost
,CostofSample
,Cases
,RetailUnitsmjn
,RetailPricemjn
,Date_id
,Source_Filename as SourceFile
FROM dedup_samplecall;

CREATE OR REPLACE TEMP VIEW staging_2 as
SELECT
a.hashkey
,concat('$source','_',coalesce(b.country, c.country),'_', a.SampleCallSrcId) as SampleCallID
,a.SampleCallSrcId
,a.IsDeleted
,a.Name
,a.CurrencyIsoCode
,coalesce(b.country, c.country) as country
,a.CreatedDate
,a.CreatedById
,a.LastModifiedDate
,a.LastModifiedById
,a.SystemModstamp
,a.LastActivityDate
,concat('$source','_',coalesce(b.country, c.country),'_', a.AccountSrcId) as AccountId
,a.AccountSrcId
,a.CallDate
,a.IsParentCall
,a.QuantityId
,a.LotId
,concat('$source','_',coalesce(b.country, c.country),'_', a.CallSrcId) as CallId
,a.CallSrcId
,concat('$source','_',coalesce(b.country, c.country),'_', a.ProductSrcId) as ProductId
,a.ProductSrcId
,a.ManufacturerId
,a.DeliveryType
,a.ProductCost
,a.CostofSample
,a.Cases
,a.RetailUnitsmjn
,a.RetailPricemjn
,a.SourceFile
,CURRENT_TIMESTAMP() AS ETLDate
,'$source' AS source
,NULL AS DQ
,NULL AS DQR
FROM staging_1 a
LEFT JOIN mart.call b
ON a.CallSrcId=b.CallSrcId
LEFT JOIN mart.accounthistory_2 c
ON a.AccountSrcId = c.AccountSrcId;

CREATE OR REPLACE TEMP VIEW merge_final as
SELECT * FROM
(SELECT 
hashkey
,SampleCallID
,SampleCallSrcId
,IsDeleted
,Name
,CurrencyIsoCode
,country
,CreatedDate
,CreatedById
,LastModifiedDate
,LastModifiedById
,SystemModstamp
,LastActivityDate
,AccountId
,AccountSrcId
,CallDate
,IsParentCall
,QuantityId
,LotId
,CallId
,CallSrcId
,ProductId
,ProductSrcId
,ManufacturerId
,DeliveryType
,ProductCost
,CostofSample
,Cases
,RetailUnitsmjn
,RetailPricemjn
,SourceFile
,ETLDate
,source
,DQ
,DQR
,row_number() OVER (PARTITION BY SampleCallId ORDER BY LastmodifiedDate desc) as row_num  
from staging_2)
where row_num = 1