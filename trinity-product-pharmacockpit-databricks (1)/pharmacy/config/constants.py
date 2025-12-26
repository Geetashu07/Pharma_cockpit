from enum import Enum

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()


class Repo(Enum):
    """Enum representing Azure DevOps repositories."""

    ADF = "trinity-product-pharmacockpit-adf"
    CONFIG = "trinity-product-pharmacockpit-configs"
    DATABRICKS = "trinity-product-pharmacockpit-databricks"


AZURE_DEVOPS_BASE_URL = (
    "https://dev.azure.com/RB-Group/IT_and_D_Project/_apis/git/repositories"
)


def get_repo_items_endpoint(repo: Repo) -> str:
    """Returns the items endpoint for a given repository."""
    return f"{AZURE_DEVOPS_BASE_URL}/{repo.value}/items"


AZURE_DEVOPS_ADF_REPO_ITEMS_ENDPOINT = get_repo_items_endpoint(Repo.ADF)
AZURE_DEVOPS_CONFIG_REPO_ITEMS_ENDPOINT = get_repo_items_endpoint(Repo.CONFIG)
AZURE_DEVOPS_DATABRICKS_REPO_ITEMS_ENDPOINT = get_repo_items_endpoint(Repo.DATABRICKS)
