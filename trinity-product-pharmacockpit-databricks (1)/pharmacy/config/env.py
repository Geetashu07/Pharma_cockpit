from enum import Enum

from py4j.protocol import Py4JJavaError

from pharmacy.config.constants import spark


class Workspace(Enum):
    """Mapping between environment and workspace id. Workspace id is obtained from the workspace URL https://adb-{workspace_id}.{xx}.azuredatabricks.net"""

    dev = "4826308381940078"
    prod = "7361482389838854"


def get_current_environment():
    """Get the env name string based on the workspace id"""
    try:
        workspace_id = spark.conf.get(
            "spark.databricks.clusterUsageTags.clusterOwnerOrgId"
        )
    except Py4JJavaError:
        workspace_id = Workspace.dev.value

    for env in Workspace:
        if workspace_id == env.value:
            return env.name

    raise Exception("Unrecognised databricks workspace")


ENVIRONMENT = get_current_environment()
