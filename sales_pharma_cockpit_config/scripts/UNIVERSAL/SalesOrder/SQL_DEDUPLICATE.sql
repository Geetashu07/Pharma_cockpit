CREATE OR REPLACE TEMPORARY VIEW DEDUP_SalesOrder AS
select 
*
FROM
(
SELECT
ROW_NUMBER() OVER (PARTITION BY (TRIM(REPLACE(REPLACE(UPPER(SalesOrderSrcId),char(10),''),char(13),'')), Country) ORDER BY coalesce(date_format(cast(LastModifiedDate as timestamp),'yyyyMMdd'), SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8)) DESC) AS rowNum,
TRIM(REPLACE(REPLACE(UPPER(SalesOrderSrcId),char(10),''),char(13),'')) as SalesOrderSrcId,
BillingAddressLine1,
BillingAddressLine2,
BillingCity,
BillingCountry,
BillingPostalCode,
BillingState,
TRIM(REPLACE(REPLACE(UPPER(CallSrcId),char(10),''),char(13),'')) as CallSrcId,
Country,
CreatedDate,
Currency,
CustPONumber,
OrderStatus as OrderStatus_LOV,
DeliveryDateKey,
DeliveryStatus as DeliveryStatus_LOV,
TRIM(REPLACE(REPLACE(UPPER(ExecAccountSrcId),char(10),''),char(13),'')) as ExecAccountSrcId,
TRIM(REPLACE(REPLACE(UPPER(ExternalDeliveryId),char(10),''),char(13),'')) as ExternalDeliveryId,
TRIM(REPLACE(REPLACE(UPPER(ExternalOrderId),char(10),''),char(13),'')) as ExternalOrderId,
IsDeleted,
LastModifiedDate,
SUBSTRING(Source_Filename, instr(Source_Filename, 'date_id')+8 ,8) as date_id,
OrderAmountDiscount,
OrderAmountGross,
OrderAmountNet,
OrderDateKey,
OrderQuantityDelivered,
OrderQuantityFree,
OrderQuantityOrdered,
OrderType as OrderType_LOV,
DistributorDiscountAmount,
TRIM(REPLACE(REPLACE(UPPER(SalesRepSrcId),char(10),''),char(13),'')) as SalesRepSrcId,
TRIM(REPLACE(REPLACE(UPPER(SalesTerritorySrcId),char(10),''),char(13),'')) as SalesTerritorySrcId,
ShipAddressLine1,
ShipAddressLine2,
ShipCity,
ShipCountry,
ShipPostalCode,
ShipState,
Source_Filename AS SourceFile,
TRIM(REPLACE(REPLACE(UPPER(WholesalerSrcId),char(10),''),char(13),'')) as WholesalerSrcId,
'Universal' as Source,
current_timestamp() as ETLDate,
null as DQ,
null as DQR
FROM land_SalesOrder
)
WHERE rowNum =1;