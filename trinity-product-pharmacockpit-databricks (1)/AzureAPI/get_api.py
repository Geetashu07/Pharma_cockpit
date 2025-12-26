"""This module creates global variables to be used in ETL processes."""
import json

import IPython

from AzureAPI.azure_api import AzureAPI
from pharmacy.config.constants import (
    AZURE_DEVOPS_CONFIG_REPO_ITEMS_ENDPOINT as repo_endpoint,
)
from pharmacy.config.env import Workspace

# create spark and dbutils object
spark = IPython.get_ipython().user_ns["spark"]
dbutils = IPython.get_ipython().user_ns["dbutils"]

# determine which environment notebook is in
workspace_id = (
    spark.conf.get("spark.databricks.workspaceUrl").split("-")[1].split(".")[0]
)

# reevaluate dev, qa and prod to true or false by comparing with
# current workspace id
is_dev = workspace_id == Workspace.dev.value

if is_dev:
    # instantiate API to retrieve sql scripts, set root to false
    DEVOPS_CREDENTIALS = {
        "username": "srv.trinity.nongxp@reckitt.com",
        "token": dbutils.secrets.get("TRINITY-PHARMA-SECRET", "sn-srv-ado-pat-token"),
        "repository": repo_endpoint,
    }
    API = AzureAPI(
        DEVOPS_CREDENTIALS["username"],
        DEVOPS_CREDENTIALS["token"],
        DEVOPS_CREDENTIALS["repository"],
    )
    ROOT_DIR = False
    print("This is development environment...")
    print("API object created.")
    print(f"ROOT_DIR: {ROOT_DIR}")

else:
    # collect sql scripts from blob, api is false, root_dir is mount path to root blob
    API = False
    ROOT_DIR = "/dbfs/mnt/salesexecfsdlg2/"
    print("This is not a development environment...")
    print("API is False.")
    print(f"ROOT_DIR: {ROOT_DIR}")
