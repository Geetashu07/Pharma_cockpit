select
A.SalesOrderSrcId  AS ORDER_NO
,(row_number() OVER (PARTITION by A.Source, A.SalesOrderSrcId ORDER by D.DeliveryDateKey, CASE WHEN A.Source = 'Newspage_PH' THEN A.ExecProductSrcId ELSE B.ExternalId2 END)) * 10 AS LINE_NO
,CASE
  WHEN A.Source = 'Newspage_PH' THEN A.ExecProductSrcId
  ELSE B.ExternalId2
END AS PROD_SKU_CODE
,CASE
  WHEN A.Source = 'Newspage_PH' THEN C.AccountSrcId
  ELSE C.ExternalId2
END AS CUST_ST_CODE
,concat(left(D.DeliveryDateKey,4) , '-' ,left(right(D.DeliveryDateKey,4),2), '-',right(D.DeliveryDateKey,2)) AS INVOICE_DATE
,'2099-12-31' AS CANCEL_DATE
,concat(left(A.OrderDateKey,4) , '-' ,left(right(A.OrderDateKey,4),2), '-',right(A.OrderDateKey,2)) AS TRANSACTION_DATE
,concat(left(A.OrderDateKey,4) , '-' ,left(right(A.OrderDateKey,4),2), '-',right(A.OrderDateKey,2))  AS ORDER_CREATION_DATE
,'EA' AS UNIT_OF_MEAS
,'IIT0201' AS MRA_CODE
,'NA' AS STATUS_CODE_NEXT
,'NA' AS STATUS_CODE_LAST
,'NA' AS REASON_CODE
,concat(left(DeliveryDateKey,4) , '-' ,left(right(DeliveryDateKey,4),2), '-',right(DeliveryDateKey,2))  AS ACTUAL_DELIVERY_DATE
,concat(left(DeliveryDateKey,4) , '-' ,left(right(DeliveryDateKey,4),2), '-',right(DeliveryDateKey,2)) AS DATEFOR_GL_VOUCHER
,'9999-12-31' AS ORIGINAL_PROMISED_DELIVARY_DATE
,'9999-12-31' AS PROMISED_DELIVERY_DATE
,'9999-12-31' AS EXPECTED_DELIVERY_DATE
,'9999-12-31' AS GOODS_RECEIPT_DATE
,'9999-12-31' AS USER_RESERVED_DATE
,'9999-12-31' AS PROMISED_SHIPMENT_DATE
,'9999-12-31' AS REQUESTER_DELIVERY_DATE
,concat(left(A.OrderDateKey,4) , '-' ,left(right(A.OrderDateKey,4),2), '-',right(A.OrderDateKey,2)) AS PRICE_EFFECTIVE_DATE
,'NA' AS REASON_DESC
,'HO' AS ORDER_STATUS_CODE
,'Held Orders' AS ORDER_STATUS_DESC
,'EUR' AS CRNCY_CODE
,'TO' AS ORDER_TYPE_CODE
,'9999-12-31' AS CREDIT_NOTE_DATE
, CAST(A.ItemAmountNet AS FLOAT) AS SALESORDER_AMOUNT
, CAST(A.ItemQuantityOrdered AS FLOAT) AS SALESORDER_QUANTITY
,CASE WHEN A.ItemQuantityOrdered = 0 THEN 0
ELSE CAST(round(A.ItemAmountNet/A.ItemQuantityOrdered,2) AS FLOAT)
END AS PRICE_PER_UNIT
,A.ItemAmountGross - A.ItemAmountNet AS NET_INVOICE_AMOUNT_CR
,0 AS SALESORDER_BACK_ORDER_QUANTITY
,'NA' AS HOLD_ORDER_CODE
,NULL AS PO_NUMBER
,0 AS INVOICE_NUMBER
,NULL AS INVOICE_TYPE
,0 AS WEIGHT
,0 AS LIST_PRICE
,'NA' AS CUSTOM01_TEXT
,'NA' AS CUSTOM02_TEXT
,'NA' AS CUSTOM03_TEXT
,'NA' AS CUSTOM04_TEXT
,'NA' AS CUSTOM05_TEXT
,'NA' AS CUSTOM06_TEXT
,'NA' AS CUSTOM07_TEXT
,'NA' AS CUSTOM08_TEXT
,'NA' AS CUSTOM09_TEXT
,'NA' AS CUSTOM10_TEXT
,'NA' AS CUSTOM11_TEXT
,'NA' AS CUSTOM12_TEXT
,'NA' AS CUSTOM13_TEXT
,'NA' AS CUSTOM14_TEXT
,'NA' AS CUSTOM15_TEXT
,'NA' AS CUSTOM16_TEXT
,'NA' AS CUSTOM17_TEXT
,'NA' AS CUSTOM18_TEXT
,'NA' AS CUSTOM19_TEXT
,'NA' AS CUSTOM20_TEXT
,'9999-12-31' AS CUSTOM21_DATE
,'9999-12-31' AS CUSTOM22_DATE
,'9999-12-31' AS CUSTOM23_DATE
,'9999-12-31' AS CUSTOM24_DATE
,'9999-12-31' AS CUSTOM25_DATE
,'9999-12-31' AS CUSTOM26_DATE
,'9999-12-31' AS CUSTOM27_DATE
,'9999-12-31' AS CUSTOM28_DATE
,'9999-12-31' AS CUSTOM29_DATE
,'9999-12-31' AS CUSTOM30_DATE
,0 AS CUSTOM31_NUMERIC
,0 AS CUSTOM32_NUMERIC
,0 AS CUSTOM33_NUMERIC
,0 AS CUSTOM34_NUMERIC
,0 AS CUSTOM35_NUMERIC
,0 AS CUSTOM36_NUMERIC
,0 AS CUSTOM37_NUMERIC
,0 AS CUSTOM38_NUMERIC
,0 AS CUSTOM39_NUMERIC
,0 AS CUSTOM40_NUMERIC
from
 gold.salesorderitem as  A 
left join gold.execproduct as B on A.ExecProductId = B.ExecProductId
left join  gold.salesorder as D on  D.SalesOrderId = A.SalesOrderId
left join gold.account_2 as C on D.ExecAccountId = C.ExecAccountId
WHERE 
A.OrderDateKey >= '2019-01-01'
AND A.country = 'IT'
-- and A.OrderStatus_LOV  not in ('CANC','APPR','HOLD','OPEN')
and ((A.OrderStatus_LOV not in ('CANC','APPR','HOLD','OPEN') and A.Source = 'Cegedim 46 File') or (A.OrderStatus_LOV IN ('S - Inviato a SAP', 'A - Approvato', 'S', 'A') and A.Source = 'Newspage_PH'))
AND D.OrderType_LOV = 'Transfer'
and C.iscurrent = 1
and C.isLatest = 1