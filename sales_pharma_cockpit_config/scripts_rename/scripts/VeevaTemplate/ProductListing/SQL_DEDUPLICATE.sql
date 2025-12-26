CREATE OR REPLACE TEMP VIEW dedupProductListing AS
SELECT CAST(date_format(CreatedDate, 'yyyyMMdd') as INT) AS Date_Id,
      SHA1(CONCAT_WS("_", ProductListingSrcId, AccountSrcId, ProductSrcId, Currency, Comments, DeListedReason, Status, IsDeleted)) AS Hashkey,
       * FROM (
  SELECT ROW_NUMBER() OVER(PARTITION BY Id, CurrencyIsoCode, CreatedById, Account_vod__c, RB_Comments__c, RB_DeListed_Reason__c, RB_Product__c, RB_Status__c, IsDeleted ORDER BY SystemModstamp) as row_num
       , Id as ProductListingSrcId
       , CurrencyIsoCode as Currency
       , CreatedById as CreatedBySrcId
       , Account_vod__c as AccountSrcId
       , RB_Comments__c as Comments
       , RB_DeListed_Reason__c as DeListedReason
       , RB_Product__c as ProductSrcId
       , RB_Status__c as Status
       , IsDeleted
       , CreatedDate
       , '$source' as Source
       , SystemModstamp as LastModifiedDate  --Using systemModStamp as LMD because it shows LMD of records even if it was changed by a trigger / process etc and not just user
       , Source_Filename as SourceFile
  from LAND_productListing
  ) where row_num = 1