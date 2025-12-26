import os
import re

from pyspark.sql.connect.dataframe import DataFrame

from pharmacy.config.env import ENVIRONMENT
from pharmacy.utils.utils import load_yaml

CONFIG = None

try:
    # Must be a UC volume path starting with /Volumes
    CONFIG_PATH = os.environ["PHARMACY_CONFIG_PATH"]
except KeyError:
    # This will only work on local, to test on local
    CONFIG_PATH = f"{pathlib.Path(__file__).parent.resolve()}/{ENVIRONMENT}.yaml"

try:
    CONFIG = load_yaml(CONFIG_PATH)
except Exception as e:
    raise ValueError("Couldn't find the config file") from e


_VARIABLE_REGEX = re.compile(r"^[a-zA-Z0-9_]+$")


class Catalog:
    __CATALOGCONFIG = CONFIG["catalog"]

    class __Catalog:
        def __init__(self, name: str):
            self.__name = name

        def use_catalog(self):
            spark.sql(f"USE CATALOG {self.__name}")

        @property
        def name(self):
            return self.__name

        def qualified_table_name(self, schema: str, table: str) -> str:
            return f"{self.qualified_schema_name(schema)}.{table}"

        def qualified_schema_name(self, schema: str) -> str:
            return f"{self.__name}.{schema}"

        def table_exists(self, schema: str, table: str) -> bool:
            qualified_table_name = self.qualified_table_name(schema, table)
            return spark.catalog.tableExists(qualified_table_name)

        def get_df(self, schema: str, table: str) -> DataFrame:
            return spark.read.table(self.qualified_table_name(schema, table))

        def get_history(self, schema: str, table: str, limit: int = None) -> DataFrame:
            return DeltaTable.forName(
                spark, self.qualified_table_name(schema, table)
            ).history(limit)

        def get_volume_path(self, schema: str) -> str:
            return f"/Volumes/{self.__name}/{schema}/ev_{self.__name}_db_{schema}"

    for __key, __value in __CATALOGCONFIG.items():
        if not _VARIABLE_REGEX.match(__key):
            continue

        __catalog = __Catalog(__value["name"])
        locals()[__key] = __catalog

    @classmethod
    def get_catalog(cls, name: str = "trinity_dev_domain_sales"):
        for member in [
            attr
            for attr in vars(Catalog).keys()
            if not callable(getattr(Catalog, attr)) and not attr.startswith("_")
        ]:
            catalog = getattr(Catalog, member)
            if isinstance(catalog, cls.__Catalog) and catalog.name == name:
                return catalog
