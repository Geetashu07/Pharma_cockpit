from typing import Union

from pharma.config.lakehouse import LakehouseConfig
from pharma.constants import Datasource, DataSubDomain, Layer, Usecase
from pharma.env.env import Catalog, CatalogManager
from pharma.lakehouse.io.reader import EntityReader
from pharma.lakehouse.io.writer import EntityWriter
from pharma.lakehouse.transform import EntityTransformer


class EntityManager:
    """Manager class for handling entity operations such as reading, transforming, and writing."""

    def __init__(
        self,
        lakehouse_id: Union[Datasource, Usecase],
        entity_id: str,
        layer_id: Layer,
        data_sub_domain: DataSubDomain = DataSubDomain.PHARMA,
        catalog: Catalog = CatalogManager.sales_catalog,
    ) -> None:
        """
        Initialize the EntityManager.

        Args:
            lakehouse_id (Union[Datasource, Usecase]): The Datasource / Usecase identifier.
            entity_id (str): The entity identifier.
            layer_id (Layer): The data layer identifier.
            data_sub_domain (DataSubDomain): The data subdomain. Defaults to DataSubDomain.SALES.
            catalog (Catalog): The catalog instance. Defaults to Catalog.sales_catalog.
        """
        self.lakehouse_id = lakehouse_id
        self.entity_id = entity_id
        self.layer_id = layer_id
        self.data_sub_domain = data_sub_domain
        self.catalog = catalog

        self.lakehouse_config = LakehouseConfig(
            self.lakehouse_id, self.data_sub_domain, self.catalog
        )

        self.entity_config = self.lakehouse_config.get_entity_config(
            self.entity_id, self.layer_id
        )

        self.entity_reader = EntityReader(
            self.lakehouse_config, self.entity_config, self.layer_id
        )

        self.entity_transformer = EntityTransformer(self.entity_config, self.layer_id)

        self.entity_writer = EntityWriter(
            self.lakehouse_config, self.entity_config, self.layer_id
        )

    @property
    def schema(self) -> str:
        """
        Get the Unity Catalog schema for the entity.

        Returns:
            str: The schema name.
        """
        return self.lakehouse_config.get_uc_schema(self.layer_id)

    @property
    def qualified_table_name(self) -> str:
        """
        Get the fully qualified table name for the entity.

        Returns:
            str: The fully qualified table name.
        """
        return self.lakehouse_config.qualified_table_name(self.entity_id, self.layer_id)
