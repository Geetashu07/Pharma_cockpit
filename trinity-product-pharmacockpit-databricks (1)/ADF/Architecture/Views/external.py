# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.config import Catalog
from pharmacy.utils import create_view, get_view_definition

# COMMAND ----------

# MAGIC %md
# MAGIC ## Constants

# COMMAND ----------

SALES_CATALOG = f"{Catalog.sales_catalog.name}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## v_ext_transferorders

# COMMAND ----------

view = "sales_pharma_cockpit_gold.v_ext_transferorders"
view_comment = """COMMENT "- ***Consumer Squad***: IMEX L4
- ***Consumer Product Owner***: Veman (veman.keesara@reckitt.com)
- ***Purpose***: The Transfer Order for the Italian market refer to orders entered through Pharma CRM and directly processed by the distributor, which means they are not immediately visible in SAP ECC. These orders represent the indirect go-to-market channel. Not having visibility on these numbers limits the sales force from having a complete view of total sales. Usually, they must wait until the end of the month when distributors reconcile with Reckitt on the stock used. This view is shared with the IMEX team for addressing this gap" """
grants = {
    "Azure - Group - All - Trinity - Role - Data Engineer - PT Convergence": ["SELECT"]
}
view_definition = f"""
select
  soi.SalesOrderSrcId as ORDER_NO,
  (
    row_number() over (
        partition by soi.Source, soi.SalesOrderSrcId
        order by
          so.DeliveryDateKey,
          case
            when soi.Source = 'Newspage_PH' then soi.ExecProductSrcId
            else ep.ExternalId2
          end
      )
  )
  * 10 as LINE_NO,
  case
    when soi.Source = 'Newspage_PH' then soi.ExecProductSrcId
    else ep.ExternalId2
  end as PROD_SKU_CODE,
  case
    when soi.Source = 'Newspage_PH' then a.AccountSrcId
    else a.ExternalId2
  end as CUST_ST_CODE,
  concat(
    left(so.DeliveryDateKey, 4),
    '-',
    left(right(so.DeliveryDateKey, 4), 2),
    '-',
    right(so.DeliveryDateKey, 2)
  ) as INVOICE_DATE,
  '2099-12-31' as CANCEL_DATE,
  concat(
    left(soi.OrderDateKey, 4),
    '-',
    left(right(soi.OrderDateKey, 4), 2),
    '-',
    right(soi.OrderDateKey, 2)
  ) as TRANSACTION_DATE,
  concat(
    left(soi.OrderDateKey, 4),
    '-',
    left(right(soi.OrderDateKey, 4), 2),
    '-',
    right(soi.OrderDateKey, 2)
  ) as ORDER_CREATION_DATE,
  'EA' as UNIT_OF_MEAS,
  'IIT0201' as MRA_CODE,
  'NA' as STATUS_CODE_NEXT,
  'NA' as STATUS_CODE_LAST,
  'NA' as REASON_CODE,
  concat(
    left(DeliveryDateKey, 4),
    '-',
    left(right(DeliveryDateKey, 4), 2),
    '-',
    right(DeliveryDateKey, 2)
  ) as ACTUAL_DELIVERY_DATE,
  concat(
    left(DeliveryDateKey, 4),
    '-',
    left(right(DeliveryDateKey, 4), 2),
    '-',
    right(DeliveryDateKey, 2)
  ) as DATE_FOR_GL_VOUCHER,
  '9999-12-31' as ORIGINAL_PROMISED_DELIVERY_DATE,
  '9999-12-31' as PROMISED_DELIVERY_DATE,
  '9999-12-31' as EXPECTED_DELIVERY_DATE,
  '9999-12-31' as GOODS_RECEIPT_DATE,
  '9999-12-31' as USER_RESERVED_DATE,
  '9999-12-31' as PROMISED_SHIPMENT_DATE,
  '9999-12-31' as REQUESTER_DELIVERY_DATE,
  concat(
    left(soi.OrderDateKey, 4),
    '-',
    left(right(soi.OrderDateKey, 4), 2),
    '-',
    right(soi.OrderDateKey, 2)
  ) as PRICE_EFFECTIVE_DATE,
  'NA' as REASON_DESC,
  'HO' as ORDER_STATUS_CODE,
  'Held Orders' as ORDER_STATUS_DESC,
  'EUR' as CRNCY_CODE,
  'TO' as ORDER_TYPE_CODE,
  '9999-12-31' as CREDIT_NOTE_DATE,
  CAST(soi.ItemAmountNet as float) as SALESORDER_AMOUNT,
  CAST(soi.ItemQuantityOrdered as float) as SALESORDER_QUANTITY,
  case
    when soi.ItemQuantityOrdered = 0 then 0
    else CAST(round(soi.ItemAmountNet / soi.ItemQuantityOrdered, 2) as float)
  end as PRICE_PER_UNIT,
  soi.ItemAmountGross - soi.ItemAmountNet as NET_INVOICE_AMOUNT_CR,
  0 as SALESORDER_BACK_ORDER_QUANTITY,
  'NA' as HOLD_ORDER_CODE,
  null as PO_NUMBER,
  0 as INVOICE_NUMBER,
  null as INVOICE_TYPE,
  0 as WEIGHT,
  0 as LIST_PRICE,
  'NA' as CUSTOM01_TEXT,
  'NA' as CUSTOM02_TEXT,
  'NA' as CUSTOM03_TEXT,
  'NA' as CUSTOM04_TEXT,
  'NA' as CUSTOM05_TEXT,
  'NA' as CUSTOM06_TEXT,
  'NA' as CUSTOM07_TEXT,
  'NA' as CUSTOM08_TEXT,
  'NA' as CUSTOM09_TEXT,
  'NA' as CUSTOM10_TEXT,
  'NA' as CUSTOM11_TEXT,
  'NA' as CUSTOM12_TEXT,
  'NA' as CUSTOM13_TEXT,
  'NA' as CUSTOM14_TEXT,
  'NA' as CUSTOM15_TEXT,
  'NA' as CUSTOM16_TEXT,
  'NA' as CUSTOM17_TEXT,
  'NA' as CUSTOM18_TEXT,
  'NA' as CUSTOM19_TEXT,
  'NA' as CUSTOM20_TEXT,
  '9999-12-31' as CUSTOM21_DATE,
  '9999-12-31' as CUSTOM22_DATE,
  '9999-12-31' as CUSTOM23_DATE,
  '9999-12-31' as CUSTOM24_DATE,
  '9999-12-31' as CUSTOM25_DATE,
  '9999-12-31' as CUSTOM26_DATE,
  '9999-12-31' as CUSTOM27_DATE,
  '9999-12-31' as CUSTOM28_DATE,
  '9999-12-31' as CUSTOM29_DATE,
  '9999-12-31' as CUSTOM30_DATE,
  0 as CUSTOM31_NUMERIC,
  0 as CUSTOM32_NUMERIC,
  0 as CUSTOM33_NUMERIC,
  0 as CUSTOM34_NUMERIC,
  0 as CUSTOM35_NUMERIC,
  0 as CUSTOM36_NUMERIC,
  0 as CUSTOM37_NUMERIC,
  0 as CUSTOM38_NUMERIC,
  0 as CUSTOM39_NUMERIC,
  0 as CUSTOM40_NUMERIC
from
  {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_salesorderitem as soi
    left join {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_execproduct as ep
      on soi.ExecProductId = ep.ExecProductId
    left join {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_salesorder as so
      on so.SalesOrderId = soi.SalesOrderId
    left join {SALES_CATALOG}.sales_pharma_cockpit_gold.gold_views_account_2 as a
      on so.ExecAccountId = a.ExecAccountId
where
  soi.OrderDateKey >= '2019-01-01'
  and soi.country = 'IT'
  and (
    (
      soi.OrderStatus_LOV not in ('CANC', 'APPR', 'HOLD', 'OPEN')
      and soi.Source = 'Cegedim 46 File'
    )
    or (
      soi.OrderStatus_LOV IN ('S - Inviato a SAP', 'A - Approvato', 'S', 'A')
      and soi.Source = 'Newspage_PH'
    )
  )
  and so.OrderType_LOV = 'Transfer'
  and a.IsCurrent
  and a.IsLatest
"""

# COMMAND ----------

create_view(
    view=view, view_definition=view_definition, view_comment=view_comment, grants=grants
)

# COMMAND ----------
