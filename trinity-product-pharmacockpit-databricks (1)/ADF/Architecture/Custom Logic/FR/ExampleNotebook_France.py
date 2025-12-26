# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC This is dummy notebook for France, it is just strictly for "following along" implementation
# MAGIC
# MAGIC Repo for configs: https://dev.azure.com/RBPulse/Pulse%20Data/_git/SalesEx_ADFConfigs?path=/ADFConfigs/General/custom_scripts.csv&version=GBmaster&_a=contents
# MAGIC
# MAGIC
# MAGIC If you want to add new notebook, just add new config line to mentioned repo and create new notebook via standard process of pushing new notebooks
# MAGIC
# MAGIC
# MAGIC
# MAGIC country,path,batch,isNotebook
# MAGIC FR,FR/ExampleNotebook_France,1,1
# MAGIC
# MAGIC 1st parameter: (which trigger based on country you want it to be run with salesexouter adf pipeline daily)
# MAGIC
# MAGIC 2nd parameter: (path to notebook)
# MAGIC
# MAGIC 3rd parameter: (in which batch you would like this notebook to be)
# MAGIC
# MAGIC 4th parameter: (if 1 - then it uses notebook logic, if 0 - it uses sql scripts)

# COMMAND ----------

print("Dummy Notebook")
