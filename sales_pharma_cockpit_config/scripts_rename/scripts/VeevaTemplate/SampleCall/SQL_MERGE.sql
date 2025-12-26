MERGE INTO mart.SampleCall AS TGT
USING merge_final AS SRC
ON TGT.SampleCallId=SRC.SampleCallId 
AND TGT.Source='$source' 
AND TGT.Country in $countries
AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
--If hash key already in target extend territory to new min and max start dates 
TGT.hashkey = SRC.hashkey
,TGT.SampleCallID = SRC.SampleCallID
,TGT.SampleCallSrcId = SRC.SampleCallSrcId
,TGT.IsDeleted = SRC.IsDeleted
,TGT.Name = SRC.Name
,TGT.CurrencyIsoCode = SRC.CurrencyIsoCode
,TGT.country = SRC.country
,TGT.CreatedDate = SRC.CreatedDate
,TGT.CreatedById = SRC.CreatedById
,TGT.LastModifiedDate = SRC.LastModifiedDate
,TGT.LastModifiedById = SRC.LastModifiedById
,TGT.SystemModstamp = SRC.SystemModstamp
,TGT.LastActivityDate = SRC.LastActivityDate
,TGT.AccountId = SRC.AccountId
,TGT.AccountSrcId = SRC.AccountSrcId
,TGT.CallDate = SRC.CallDate
,TGT.IsParentCall = SRC.IsParentCall
,TGT.QuantityId = SRC.QuantityId
,TGT.LotId = SRC.LotId
,TGT.CallId = SRC.CallId
,TGT.CallSrcId = SRC.CallSrcId
,TGT.ProductId = SRC.ProductId
,TGT.ProductSrcId = SRC.ProductSrcId
,TGT.ManufacturerId = SRC.ManufacturerId
,TGT.DeliveryType = SRC.DeliveryType
,TGT.ProductCost = SRC.ProductCost
,TGT.CostofSample = SRC.CostofSample
,TGT.Cases = SRC.Cases
,TGT.RetailUnitsmjn = SRC.RetailUnitsmjn
,TGT.RetailPricemjn = SRC.RetailPricemjn
,TGT.SourceFile = SRC.SourceFile
,TGT.ETLDate = SRC.ETLDate
,TGT.source = SRC.source
,TGT.DQ = SRC.DQ
,TGT.DQR = SRC.DQR
--If hash key new insert
WHEN NOT MATCHED THEN INSERT
(hashkey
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
,DQR)
VALUES 
(
SRC.hashkey
,SRC.SampleCallID
,SRC.SampleCallSrcId
,SRC.IsDeleted
,SRC.Name
,SRC.CurrencyIsoCode
,SRC.country
,SRC.CreatedDate
,SRC.CreatedById
,SRC.LastModifiedDate
,SRC.LastModifiedById
,SRC.SystemModstamp
,SRC.LastActivityDate
,SRC.AccountId
,SRC.AccountSrcId
,SRC.CallDate
,SRC.IsParentCall
,SRC.QuantityId
,SRC.LotId
,SRC.CallId
,SRC.CallSrcId
,SRC.ProductId
,SRC.ProductSrcId
,SRC.ManufacturerId
,SRC.DeliveryType
,SRC.ProductCost
,SRC.CostofSample
,SRC.Cases
,SRC.RetailUnitsmjn
,SRC.RetailPricemjn
,SRC.SourceFile
,SRC.ETLDate
,SRC.source
,SRC.DQ
,SRC.DQR
)