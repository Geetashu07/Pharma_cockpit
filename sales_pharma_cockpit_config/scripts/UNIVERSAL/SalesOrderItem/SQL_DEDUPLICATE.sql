CREATE OR REPLACE TEMPORARY VIEW DEDUP_SALESORDERITEM AS
SELECT
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(SalesOrderItemSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(SalesOrderItemSrcId),char(10),''),char(13),'')) as SalesOrderItemSrcId,
Country,
CreatedDate,
Currency,
DeliveryStatus as DeliveryStatus_LOV,
TRIM(REPLACE(REPLACE(UPPER(ExecProductSrcId),char(10),''),char(13),'')) as ExecProductSrcId,
IsDeleted,
IsDiscounted,
IsFreeGoods,
ItemAmountDiscount,
ItemAmountGross,
ItemAmountNet,
ItemQuantityDelivered,
ItemQuantityFree,
ItemQuantityOrdered,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
OrderDateKey,
TRIM(REPLACE(REPLACE(UPPER(SalesOrderSrcId),char(10),''),char(13),'')) as SalesOrderSrcId,
Source_Filename AS SourceFile,
'Universal' as Source,
current_timestamp() as ETLDate
FROM LAND_SalesOrderItem
)
WHERE rowNum =1;