# Databricks notebook source
# MAGIC %md
# MAGIC # Notebook to be deleted?

# COMMAND ----------

notebooks_to_execute = [
    "/Workspace/Repos/Project - Pharma Cockpit/trinity-product-pharmacockpit-databricks/ADF/Architecture/Presentation/PHARMACY - FACTS",
    "/Workspace/Repos/Project - Pharma Cockpit/trinity-product-pharmacockpit-databricks/ADF/Architecture/Presentation/PHARMACY - DIMENSIONS",
    "/Workspace/Repos/Project - Pharma Cockpit/trinity-product-pharmacockpit-databricks/ADF/Architecture/Presentation/PHARMACY - UNIVERSE",
]

# COMMAND ----------

for i in notebooks_to_execute:
    try:
        print("running: ", i)
        dbutils.notebook.run("{}".format(i), 1800)
    except:
        print(f"FAILED: ", i)

# COMMAND ----------

# #!/usr/bin/python3
# import json
# import requests
# import os
# import sys
# import getopt
# import time

# env_map={'4826308381940078':'https://adb-4826308381940078.18.azuredatabricks.net'}
# # notebook_info = json.loads(dbutils.notebook.entry_point.getDbutils().notebook().getContext().toJson())
# # dbutils.notebook.entry_point.getDbutils().notebook().getContext().safeToJson()
# # env_id=notebook_info['tags']['orgId']

# env_id = spark.conf.get("spark.databricks.workspaceUrl").split('-')[1].split('.')[0]

# # token =  dbutils.secrets.get("akv", "databricks-token")
# token =  dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sn-srv-ado-pat-token")
# workspacepath = env_map[env_id]
# folder_path = '/Shared/SalesEx_Notebooks/Architecture/Presentation'

# values = {'path': folder_path}

# resp = requests.get(workspacepath + '/api/2.0/workspace/list',
#                      data=json.dumps(values), auth=("token", token))

# COMMAND ----------

# runjson = resp.text
# d = json.loads(runjson)

# COMMAND ----------

# for x in range(len(d['objects'])):
#   if d['objects'][x]['path'] != '/Shared/SalesEx_Notebooks/Architecture/Presentation/execute_notebooks_in_folder':
#     try:
#       print('running: ',d['objects'][x]['path'])
#       dbutils.notebook.run("{}".format(d['objects'][x]['path']),1800)
#     except:
#       print(f'FAILED: ',d['objects'][x]['path'])
