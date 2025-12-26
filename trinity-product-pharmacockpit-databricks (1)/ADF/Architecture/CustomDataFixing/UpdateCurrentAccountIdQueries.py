# Databricks notebook source
# MAGIC %md
# MAGIC # This Notebook To be deleted ?

# COMMAND ----------

update_queries = {
    f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_accounthistory_2": f"""MERGE INTO trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_accounthistory_2 AS tgt USING POSCodeHierarchy src
                            ON tgt.ExecAccountId = src.OldPosCode
                                AND tgt.Source = src.Source
                                AND tgt.Country = src.Country
                            WHEN MATCHED THEN UPDATE SET
                                tgt.CurrentAccountId = src.POSCode,
                                tgt.CurrentAccountSrcId = src.SrcPOSCode"""
}

# COMMAND ----------

# update_queries = {
#   "mart.callattendee" : """MERGE INTO mart.callattendee AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.displayaudit" : """MERGE INTO mart.displayaudit AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.distributionaudit" : """MERGE INTO mart.distributionaudit AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.keymessages" : """MERGE INTO mart.keymessages AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.routeplan" : """MERGE INTO mart.routeplan AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.salesorder" : """MERGE INTO mart.salesorder AS tgt USING POSCodeHierarchy src
#                             ON tgt.ExecAccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.ExecAccountId = src.POSCode,
#                                 tgt.ExecAccountSrcId = src.SrcPOSCode""",
#   "mart.questionResponse" : """MERGE INTO mart.questionResponse AS tgt USING POSCodeHierarchy src
#                             ON tgt.AccountId = src.OldPosCode
#                                 AND tgt.Source = src.Source
#                                 AND tgt.Country = src.Country
#                             WHEN MATCHED THEN UPDATE SET
#                                 tgt.AccountId = src.POSCode,
#                                 tgt.AccountSrcId = src.SrcPOSCode"""}
