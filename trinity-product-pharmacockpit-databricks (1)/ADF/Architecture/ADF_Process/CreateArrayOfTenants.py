# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json

import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("json_input", "")
json_input = json.loads(dbutils.widgets.get("json_input"))

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Array of Tenants

# COMMAND ----------

pdf = pd.DataFrame(json_input)
pdf = (
    pdf.groupby(["active", "interface", "tenant"])["country"]
    .apply(tuple)
    .apply(str)
    .reset_index(name="countries")
)
pdf["countries"] = pdf["countries"].apply(lambda x: x.replace(",)", ")"))
dbutils.notebook.exit(pdf.to_dict(orient="records"))
