from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Union

from pharma.config.entity import EntityConfig
from pharma.config.strategy import (
    BaseReadStrategyConfig,
    DeltaWriteStrategyConfig,
    StrategyFactory,
)
from pharma.constants import DATA_DOMAIN, Datasource, DataSubDomain, Layer, Usecase
from pharma.env.env import Catalog, CatalogManager
from pharma.utils.utils import load_yaml


@dataclass
class LayerConfig:
    """Configuration for a data layer."""

    layer_id: Layer
    entities: Dict[str, Dict]
    write_strategy: Optional[DeltaWriteStrategyConfig] = None
    read_strategy: Optional[BaseReadStrategyConfig] = None
    dedup_strategy: Optional[Dict] = None

    def __post_init__(self):
        """Post-initialization processing."""
        # Convert write strategy dict to object if present
        if isinstance(self.write_strategy, dict):
            self.write_strategy = StrategyFactory.create_write_strategy(
                self.write_strategy
            )

        # Convert read strategy dict to object if present
        if isinstance(self.read_strategy, dict):
            self.read_strategy = StrategyFactory.create_read_strategy(
                self.read_strategy
            )

    def get_entity_config(self, entity_id: str) -> EntityConfig:
        """Get entity configuration with layer-level defaults."""
        entity_config = self.entities[entity_id].copy()

        # Apply layer-level defaults if config is not defined at entity level
        if not entity_config.get("write_strategy") and self.write_strategy:
            entity_config["write_strategy"] = self.write_strategy
        if not entity_config.get("read_strategy") and self.read_strategy:
            entity_config["read_strategy"] = self.read_strategy
        if not entity_config.get("dedup_strategy") and self.dedup_strategy:
            entity_config["dedup_strategy"] = self.dedup_strategy

        return EntityConfig(entity_id, **entity_config)


class LakehouseConfig:
    """Configuration class for lakehouse entities."""

    ALLOWED_LAYERS: Set[Layer] = {
        Layer.RAW,
        Layer.CONFIG,
        Layer.BRONZE,
        Layer.SILVER,
        Layer.GOLD,
    }

    def __init__(
        self,
        id: Union[Datasource, Usecase],
        data_sub_domain: DataSubDomain = DataSubDomain.PHARMA,
        catalog: Catalog = CatalogManager.sales_catalog,
    ) -> None:
        """Initialize the LakehouseConfig.

        Args:
            id (str): The datasource / usecase identifier.
            data_sub_domain (str, optional): The data subdomain. Defaults to "pharma".
            catalog (str, optional): The catalog name. Defaults to sales_catalog.

        Raises:
            ValueError: If lakehouse config cannot be loaded.
        """
        self.id = id
        self.data_sub_domain = data_sub_domain
        self.catalog = catalog
        self.config_schema_name = self.get_uc_schema(layer_id=Layer.CONFIG)
        self.lakehouse_config = self._load_lakehouse_config()

    def _load_lakehouse_config(self) -> Dict:
        """Load the lakehouse configuration file.

        Returns:
            Dict: The loaded configuration.

        Raises:
            ValueError: If config file cannot be loaded.
        """
        # Attempt to load from repo first, then from catalog volume as a fallback
        # This allows for local development and testing without needing to set up the catalog volume
        if "/.internal/" in os.getcwd():
            # In Databricks jobs using git as source, there is no fixed repo root
            path_parts = os.getcwd().split("/")
            repo_index = path_parts.index(".internal")
            repo_root = "/".join(path_parts[: repo_index + 3]) + "/"
        else:
            # Local development environment
            repo_root = (
                os.getcwd().split("trinity-product-pharmacockpit-databricks/")[0]
                + "trinity-product-pharmacockpit-databricks/"
            )
        if self.id.value in Datasource.values():
            config_path = f"{repo_root}datasources/pharma/{self.id.value}/config/{self.id.value}-lakehouse-config.yaml"
        else:
            config_path = f"{repo_root}usecases/pharma/{self.id.value}/config/{self.id.value}-lakehouse-config.yaml"

        try:
            return load_yaml(config_path)
        except Exception:
            try:
                config_path = (
                    f"{self.catalog.get_volume_path(self.config_schema_name)}/"
                    f"{self.id.value}-lakehouse-config.yaml"
                )
                return load_yaml(config_path)
            except Exception as e:
                raise ValueError(f"Failed to load lakehouse config: {str(e)}") from e

    def get_layer_config(self, layer_id: Layer) -> LayerConfig:
        """Get configuration for a specific layer.

        Args:
            layer (Layer): The layer identifier.

        Returns:
            LayerConfig: The layer configuration.

        Raises:
            ValueError: If layer is not allowed.
        """
        if layer_id not in self.ALLOWED_LAYERS:
            raise ValueError(
                f"Invalid layer_id. Must be one of {self.ALLOWED_LAYERS}. "
                f"Got {layer_id}"
            )

        layer_dict = self.lakehouse_config.get(layer_id.value, {})

        # Inject layer_id into the layer config
        layer_dict.update({"layer_id": layer_id})

        return LayerConfig(**layer_dict)

    def get_entity_config(self, entity_id: str, layer_id: Layer) -> EntityConfig:
        """Get entity configuration for a given entity and layer.

        Args:
            entity_id (str): The entity identifier.
            layer (Layer): The layer identifier.

        Returns:
            EntityConfig: The entity configuration object.

        Raises:
            KeyError: If entity_id doesn't exist in layer.
        """
        layer_config = self.get_layer_config(layer_id)
        return layer_config.get_entity_config(entity_id)

    def get_entity_ids(self, layer_id: Layer) -> List[str]:
        """Get entity configuration for a given entity and layer.

        Args:
            entity_id (str): The entity identifier.
            layer (Layer): The layer identifier.

        Returns:
            EntityConfig: The entity configuration object.

        Raises:
            KeyError: If entity_id doesn't exist in layer.
        """
        return list(self.get_layer_config(layer_id).entities.keys())

    def get_uc_schema(self, layer_id: Layer) -> str:
        """Get Unity Catalog schema for a given layer.

        Args:
            layer (Layer): The layer identifier.

        Returns:
            str: The schema name.
        """
        parts = [DATA_DOMAIN]
        if self.data_sub_domain:
            parts.append(self.data_sub_domain.value)

        if self.id == "generic":
            parts.extend([layer_id.value])
        else:
            parts.extend([self.id.value, layer_id.value])
        return "_".join(parts)

    def qualified_table_name(self, entity_id: str, layer_id: Layer) -> str:
        """Get fully qualified table name for an entity and layer.

        Args:
            entity_id (str): The entity identifier.
            layer (Layer): The layer identifier.

        Returns:
            str: The fully qualified table name.
        """
        return f"{self.catalog.name}.{self.get_uc_schema(layer_id)}.{entity_id}"
