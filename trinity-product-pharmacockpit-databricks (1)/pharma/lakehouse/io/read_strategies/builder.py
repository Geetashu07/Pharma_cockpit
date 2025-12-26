from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Protocol, Union

from pharma.config.entity import EntityConfig
from pharma.config.lakehouse import LakehouseConfig
from pharma.config.strategy import (
    AutoloaderReadStrategyConfig,
    BaseReadStrategyConfig,
    DataFrameReaderStrategyConfig,
    DeltaReadStrategyConfig,
)
from pharma.constants import Datasource, Layer, ReadStrategy, Usecase
from pharma.lakehouse.io.read_strategies.strategy import (
    AutoloaderStrategy,
    BaseReadStrategy,
    DataFrameReaderStrategy,
    DeltaStrategy,
)


class StrategyBuilder(Protocol):
    """Protocol for strategy builders."""

    def __call__(self, **kwargs) -> BaseReadStrategy: ...


class ReadStrategyFactory:
    """Factory class to create read strategy instances."""

    def __init__(self) -> None:
        self._builders: Dict[ReadStrategy, StrategyBuilder] = {}
        self._register_default_builders()

    def _register_default_builders(self) -> None:
        """Register the default strategy builders."""
        self.register_builder(ReadStrategy.DELTA, DeltaStrategyBuilder())
        self.register_builder(ReadStrategy.DATAFRAME_READER, DataFrameReaderBuilder())
        self.register_builder(ReadStrategy.AUTOLOADER, AutoloaderBuilder())

    def register_builder(
        self, strategy_name: ReadStrategy, builder: StrategyBuilder
    ) -> None:
        """Register a builder for a specific read strategy."""
        self._builders[strategy_name] = builder

    def get(self, strategy_name: ReadStrategy, **kwargs) -> BaseReadStrategy:
        """Get the appropriate read strategy based on the strategy name."""
        builder = self._builders.get(strategy_name)
        if not builder:
            raise ValueError(f"Unsupported read strategy: {strategy_name}")
        return builder(**kwargs)


class BaseStrategyBuilder(ABC):
    """Abstract base class for strategy builders."""

    @abstractmethod
    def __call__(self, **kwargs) -> BaseReadStrategy:
        """Build and return a read strategy."""
        pass

    def _apply_config_overrides(
        self, config: BaseReadStrategyConfig, options: Dict[str, Any]
    ) -> None:
        """Apply configuration overrides to the read strategy."""
        for key, value in options.items():
            if isinstance(value, dict) and hasattr(config, key):
                for inner_key, inner_value in value.items():
                    getattr(config, key, {}).update({inner_key: inner_value})
            elif isinstance(value, str) and hasattr(config, key):
                setattr(config, key, value)

    def _get_schema(self, entity_config: EntityConfig) -> Optional[str]:
        """Get the schema hints for DataFrameReader strategy."""
        columns = entity_config.columns
        fields = []
        for column in columns:
            if column.name and column.data_type:
                fields.append(f"{column.name} {column.data_type}")
        return ", ".join(fields) if fields else None


class DeltaStrategyBuilder(BaseStrategyBuilder):
    """Builder for Delta read strategy."""

    def __call__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        layer_id: Layer,
        incremental_start_time: Optional[datetime] = None,
        incremental_end_time: Optional[datetime] = None,
        **options: Dict[str, Any],
    ) -> DeltaStrategy:
        """Build Delta read strategy with configuration."""
        strategy_config = entity_config.read_strategy
        if not isinstance(strategy_config, DeltaReadStrategyConfig):
            raise ValueError(
                f"Expected DeltaReadStrategyConfig, got {type(strategy_config)}"
            )
        strategy_config.qualified_table_name = lakehouse_config.qualified_table_name(
            entity_config.name, layer_id
        )
        strategy_config.incremental_start_time = incremental_start_time
        strategy_config.incremental_end_time = incremental_end_time

        self._apply_config_overrides(strategy_config, options)

        return DeltaStrategy(strategy_config)


class DataFrameReaderBuilder(BaseStrategyBuilder):
    """Builder for DataFrameReader strategy."""

    def __call__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        partition_filters: Optional[Dict[str, List]] = None,
        **options: Dict[str, Any],
    ) -> DataFrameReaderStrategy:
        """Build DataFrameReader strategy with configuration."""
        strategy_config = entity_config.read_strategy
        if not isinstance(strategy_config, DataFrameReaderStrategyConfig):
            raise ValueError(
                f"Expected DataFrameReaderStrategyConfig, got {type(strategy_config)}"
            )
        strategy_config.path = self._get_raw_path(lakehouse_config, entity_config.name)
        schema = self._get_schema(entity_config)
        strategy_config.schema = schema
        strategy_config.partition_filters = partition_filters or {}
        self._apply_config_overrides(strategy_config, options)

        return DataFrameReaderStrategy(strategy_config)

    def _get_raw_path(self, config: LakehouseConfig, entity_id: str) -> str:
        """Get the raw data path for an entity."""
        raw_base_path = config.catalog.get_volume_path(config.get_uc_schema(Layer.RAW))
        return f"{raw_base_path}/{entity_id}"


class AutoloaderBuilder(BaseStrategyBuilder):
    """Builder for Autoloader read strategy configuration."""

    def __call__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        is_incremental: bool = True,
        is_backfill: bool = False,
        incremental_start_time: Optional[datetime] = None,
        incremental_end_time: Optional[datetime] = None,
        **options: Dict[str, Any],
    ) -> AutoloaderStrategy:
        """Build Autoloader read strategy with configuration."""
        strategy_config = entity_config.read_strategy
        if not isinstance(strategy_config, AutoloaderReadStrategyConfig):
            raise ValueError(
                f"Expected AutoloaderReadStrategyConfig, got {type(strategy_config)}"
            )
        # Set the paths
        paths = self._get_paths(lakehouse_config, entity_config, is_backfill)
        strategy_config.path = paths["source_path"]
        strategy_config.autoloader_options["cloudFiles.schemaLocation"] = paths[
            "schema_path"
        ]
        strategy_config.write_options["checkpointLocation"] = paths["checkpoint_path"]
        strategy_config.staging_path = paths["staging_path"]

        # Set reset_checkpoint if we need to fully re-process data
        strategy_config.reset_checkpoint = not is_incremental

        # Set the schema hints
        schema = self._get_schema(entity_config)
        strategy_config.autoloader_options["cloudFiles.schemaHints"] = schema

        if is_incremental:
            if incremental_start_time:
                strategy_config.file_format_options["modifiedAfter"] = (
                    incremental_start_time
                )
            if incremental_end_time:
                strategy_config.file_format_options["modifiedBefore"] = (
                    incremental_end_time
                )
        self._apply_config_overrides(strategy_config, options)

        return AutoloaderStrategy(strategy_config)

    def _get_paths(
        self, config: LakehouseConfig, entity_config: EntityConfig, is_backfill: bool
    ) -> Dict[str, str]:
        """Get all required paths for Autoloader configuration."""
        entity_id = entity_config.name
        bronze_base_path = self._get_bronze_base_path(config)
        checkpoint_folder = self._get_checkpoint_folder(config.id, is_backfill)

        return {
            "source_path": f"{self._get_raw_base_path(config)}/{entity_id}",
            "checkpoint_path": f"{bronze_base_path}/checkpoints/{checkpoint_folder}/{entity_id}",
            "schema_path": f"{bronze_base_path}/schemas/{config.id.value}/{entity_id}",
            "staging_path": f"{bronze_base_path}/staging/{config.id.value}/{entity_id}",
        }

    def _get_checkpoint_folder(
        self, datasource_id: Union[Datasource, Usecase], is_backfill: bool
    ) -> str:
        """Get the checkpoint folder name based on backfill status."""
        return (
            f"{datasource_id.value}_backfill_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            if is_backfill
            else datasource_id.value
        )

    def _get_bronze_base_path(self, config: LakehouseConfig) -> str:
        """Get the base path for Bronze layer."""
        return config.catalog.get_volume_path(config.get_uc_schema(Layer.BRONZE))

    def _get_raw_base_path(self, config: LakehouseConfig) -> str:
        """Get the base path for Raw layer."""
        return config.catalog.get_volume_path(config.get_uc_schema(Layer.RAW))
